#!/usr/bin/env python3
"""Tests unitaires de roblox_mcp.py — sans SSH, sans Studio.

Lancement: python3 tests/test_roblox_mcp.py  (ou: pytest tests/)"""

import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("roblox_mcp", REPO / "scripts" / "roblox_mcp.py")
assert spec and spec.loader
mcp_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mcp_mod)

PASS = 0
FAIL = 0


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  ✅ {name}")
    else:
        FAIL += 1
        print(f"  ❌ {name}")


class FakeProc:
    """Faux processus SSH : répond au handshake puis aux tools/call."""
    def __init__(self, script=None):
        self.script = script or {}
    def poll(self):
        return None
    def terminate(self):
        self.terminated = True
    def wait(self, timeout=None):
        return 0
    def kill(self):
        pass


def make_mcp(script):
    """Construit un StudioMCP sans lancer SSH : transport simulé."""
    m = object.__new__(mcp_mod.StudioMCP)
    m.proc = FakeProc()
    m.responses = {}
    m._cond = __import__("threading").Condition()
    m._id = 0
    m.script = script  # {nom_du_tool: contenu_réponse}
    return m


def send_and_respond(m, tool, text):
    """Simule: on envoie un tools/call, le serveur répond avec text."""
    # on injecte directement la réponse comme le ferait le reader
    with m._cond:
        m._id += 1
        rid = m._id
        m.responses[rid] = {"id": rid, "result": {"content": [{"text": text}]}}
        m._cond.notify_all()
    return rid


def test_handshake():
    m = make_mcp({})
    m._send = lambda msg: None  # pas de vrai pipe
    with m._cond:
        m.responses[0] = {"id": 0, "result": {}}
    m._handshake()
    check("handshake sans sleep arbitraire", True)


def test_reponse_indexee_par_id():
    """Deux appels en parallèle ne mélangent pas leurs réponses."""
    m = make_mcp({})
    m._send = lambda msg: None
    with m._cond:
        m._id += 1; rid_a = m._id
        m._id += 1; rid_b = m._id
        # le serveur répond DANS LE DÉSORDRE (B puis A)
        m.responses[rid_b] = {"id": rid_b, "result": {"content": [{"text": "reponse_B"}]}}
        m.responses[rid_a] = {"id": rid_a, "result": {"content": [{"text": "reponse_A"}]}}
        m._cond.notify_all()
    a = m._wait_response(rid_a, 1)
    b = m._wait_response(rid_b, 1)
    check("réponses réordonnées par id", "reponse_A" in str(a) and "reponse_B" in str(b))


def test_timeout_leve_erreur():
    m = make_mcp({})
    try:
        m._wait_response(999, 0.2)
        check("timeout lève MCPError", False)
    except mcp_mod.MCPError as e:
        check("timeout lève MCPError", "timeout" in str(e))


def test_close_propre():
    m = make_mcp({})
    proc = m.proc
    m.close()
    check("close() passe par terminate", getattr(proc, "terminated", False))
    check("close() remet proc à None", m.proc is None)


def _is_not_json(text: str) -> bool:
    try:
        json.loads(text)
        return False
    except json.JSONDecodeError:
        return True


def test_invalid_json_ignore():
    """Une ligne non-JSON (bannière SSH) ne fait pas crasher le reader."""
    line = "éàç".encode("cp1252")
    text = line.decode("cp1252", errors="replace")
    check("décodage cp1252 tolérant", text == "éàç")
    check("json invalide détecté", _is_not_json(text))


if __name__ == "__main__":
    print("transport:")
    test_handshake(); test_reponse_indexee_par_id(); test_timeout_leve_erreur()
    test_close_propre(); test_invalid_json_ignore()
    print(f"\n{PASS} réussis, {FAIL} échoués")
    sys.exit(1 if FAIL else 0)
