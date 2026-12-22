#!/usr/bin/env python3
"""Pilote Roblox Studio à distance via SSH (client MCP sur stdio).

Configuration (variables d'environnement ou défauts ci-dessous):
    MCP_SSH_TARGET   — cible SSH, ex. user@100.x.x.x
    MCP_REMOTE_CMD   — commande lancée sur la machine distante (bat MCP)

Améliorations par rapport à la v0.1 :
    - initialisation par échange réel (attente de la réponse initialize),
      plus de sleep() au hasard
    - réponses indexées par id : aucun appel perdu même si le serveur répond
      dans le désordre ou pendant un autre appel
    - vérification de la connexion SSH (ConnectTimeout, détection d'échec)
    - fermeture propre (terminate puis kill en dernier recours)
"""

import json
import os
import shlex
import subprocess
import sys
import threading
import time
from typing import Any

SSH_TARGET = os.environ.get("MCP_SSH_TARGET", "user@100.x.x.x")
REMOTE_CMD = os.environ.get("MCP_REMOTE_CMD", 'cmd.exe /c "C:\\Users\\user\\AppData\\Local\\Roblox\\mcp.bat"')
INIT_TIMEOUT = 15.0
PROTOCOL_VERSION = "2025-03-26"


class MCPError(Exception):
    """Erreur du transport MCP (timeout, déconnexion, réponse invalide)."""


class StudioMCP:
    def __init__(self, ssh_target: str | None = None, remote_cmd: str | None = None,
                 connect_timeout: float = 10.0):
        self.target = ssh_target or SSH_TARGET
        cmd = remote_cmd or REMOTE_CMD
        self.ssh_cmd = ["ssh", "-T", "-o", "BatchMode=yes",
                        "-o", f"ConnectTimeout={int(connect_timeout)}",
                        self.target, *shlex.split(cmd)]
        self.proc: subprocess.Popen | None = None
        self.responses: dict[int, dict[str, Any]] = {}
        self._cond = threading.Condition()
        self._id = 0
        self._start()

    # ---------- transport ----------

    def _start(self) -> None:
        try:
            self.proc = subprocess.Popen(
                self.ssh_cmd,
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            )
        except FileNotFoundError:
            raise MCPError("ssh introuvable — installe openssh-client") from None
        threading.Thread(target=self._reader, args=(self.proc.stdout,), daemon=True).start()
        threading.Thread(target=self._reader, args=(self.proc.stderr, True), daemon=True).start()
        self._handshake()

    def _reader(self, stream, is_err: bool = False) -> None:
        while True:
            try:
                line = stream.readline()
            except (ValueError, OSError):
                break
            if not line:
                with self._cond:
                    self._cond.notify_all()  # réveiller les appelants bloqués
                break
            text = line.decode("cp1252", errors="replace").strip()
            if is_err:
                print(f"[stderr] {text}", file=sys.stderr)
                continue
            try:
                data = json.loads(text)
            except json.JSONDecodeError:
                continue  # ligne non-JSON (bannière SSH, etc.) : on ignore
            rid = data.get("id")
            if rid is not None:
                with self._cond:
                    self.responses[rid] = data
                    self._cond.notify_all()

    def _send(self, msg: dict[str, Any]) -> None:
        assert self.proc and self.proc.stdin
        try:
            self.proc.stdin.write((json.dumps(msg) + "\n").encode())
            self.proc.stdin.flush()
        except (BrokenPipeError, OSError) as e:
            raise MCPError("Studio déconnecté (pipe cassé)") from e

    def _wait_response(self, rid: int, timeout: float) -> dict[str, Any]:
        deadline = time.monotonic() + timeout
        with self._cond:
            while rid not in self.responses:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise MCPError(f"timeout après {timeout}s (id={rid})")
                if self.proc and self.proc.poll() is not None:
                    raise MCPError("processus SSH terminé")
                self._cond.wait(remaining)
            return self.responses.pop(rid)

    def _handshake(self) -> None:
        self._send({"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": {
            "protocolVersion": PROTOCOL_VERSION, "capabilities": {},
            "clientInfo": {"name": "hermes", "version": "0.2"}}})
        self._wait_response(0, INIT_TIMEOUT)
        self._send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    # ---------- API publique ----------

    def call(self, tool: str, args: dict[str, Any], timeout: float = 25.0,
             quiet: bool = False) -> tuple[str, bool]:
        """Appelle un tool MCP, retourne (texte, is_error). Thread-safe."""
        with self._cond:
            self._id += 1
            rid = self._id
        self._send({"jsonrpc": "2.0", "id": rid, "method": "tools/call",
                    "params": {"name": tool, "arguments": args}})
        data = self._wait_response(rid, timeout)
        result = data.get("result", {})
        content = result.get("content", [])
        text = content[0].get("text", "") if content else ""
        is_err = bool(result.get("isError")) or "error" in data
        if not quiet or is_err:
            print(text[:2000])
        return text, is_err

    def luau(self, code: str, datamodel: str = "Edit", timeout: float = 25.0,
             quiet: bool = False) -> tuple[str, bool]:
        return self.call("execute_luau", {"code": code, "datamodel_type": datamodel},
                         timeout=timeout, quiet=quiet)

    def luau_print(self, code: str, datamodel: str = "Edit",
                   timeout: float = 30.0) -> tuple[str, bool]:
        return self.luau(code + "\nreturn '__OK__'", datamodel, timeout)

    def console(self) -> tuple[str, bool]:
        return self.call("get_console_output", {})

    def play(self, start: bool = True) -> tuple[str, bool]:
        return self.call("start_stop_play", {"is_start": start})

    def alive(self) -> bool:
        return self.proc is not None and self.proc.poll() is None

    def close(self, grace: float = 2.0) -> None:
        """Fermeture propre : SIGTERM puis kill après un court délai."""
        if not self.proc:
            return
        try:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=grace)
            except subprocess.TimeoutExpired:
                self.proc.kill()
        except OSError:
            pass
        finally:
            self.proc = None


def main() -> int:
    try:
        mcp = StudioMCP()
    except MCPError as e:
        print(f"❌ {e}", file=sys.stderr)
        return 1
    try:
        _, err = mcp.call("list_roblox_studios", {})
        return 1 if err else 0
    except MCPError as e:
        print(f"❌ {e}", file=sys.stderr)
        return 1
    finally:
        mcp.close()


if __name__ == "__main__":
    sys.exit(main())
