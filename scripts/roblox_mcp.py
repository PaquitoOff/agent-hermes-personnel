#!/usr/bin/env python3
"""Pilote Roblox Studio à distance via SSH (MCP over SSH)."""
import subprocess
import json
import time
import threading
import queue
import sys

# ⚠️ À adapter chez toi : IP/user de ta machine distante via Tailscale/SSH
SSH_CMD = ['ssh', '-T', '-o', 'BatchMode=yes', 'user@100.x.x.x',
           'cmd.exe', '/c', 'C:\\Users\\user\\AppData\\Local\\Roblox\\mcp.bat']

class StudioMCP:
    def __init__(self, wait_reconnect=0):
        self.proc = subprocess.Popen(SSH_CMD, stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.out_q = queue.Queue()
        self.err_q = queue.Queue()
        self._id = 0
        threading.Thread(target=self._read, args=(self.proc.stdout, self.out_q), daemon=True).start()
        threading.Thread(target=self._read, args=(self.proc.stderr, self.err_q), daemon=True).start()
        self._send({'jsonrpc':'2.0','id':1,'method':'initialize','params':{
            'protocolVersion':'2025-03-26','capabilities':{},
            'clientInfo':{'name':'hermes','version':'0.1'}}})
        time.sleep(0.5)
        self._send({'jsonrpc':'2.0','method':'notifications/initialized'})
        time.sleep(wait_reconnect or 2)

    def _read(self, stream, q):
        while True:
            try:
                line = stream.readline()
                if not line:
                    break
                q.put(line.decode('cp1252', errors='replace'))
            except Exception:
                break

    def _send(self, msg):
        try:
            self.proc.stdin.write((json.dumps(msg)+'\n').encode())
            self.proc.stdin.flush()
        except BrokenPipeError:
            print("BROKEN PIPE - Studio déconnecté", file=sys.stderr)

    def call(self, tool, args, timeout=25, quiet=False):
        """Appelle un tool MCP et retourne le texte du résultat."""
        self._id += 1
        rid = 100 + self._id
        self._send({'jsonrpc':'2.0','id':rid,'method':'tools/call',
                    'params':{'name':tool,'arguments':args}})
        start = time.time()
        while time.time() - start < timeout:
            try:
                line = self.out_q.get(timeout=1).strip()
            except queue.Empty:
                continue
            try:
                data = json.loads(line)
            except json.JSONDecodeError:
                continue
            if data.get('id') == rid:
                content = data.get('result', {}).get('content', [])
                text = content[0].get('text', '') if content else ''
                is_err = data.get('result', {}).get('isError', False)
                if not quiet or is_err:
                    print(text[:2000])
                return text, is_err
        return "TIMEOUT", True

    def luau(self, code, datamodel='Edit', timeout=25, quiet=False):
        return self.call('execute_luau', {'code': code, 'datamodel_type': datamodel},
                         timeout=timeout, quiet=quiet)

    def luau_print(self, code, datamodel='Edit', timeout=30):
        """Exécute du Luau avec un marqueur de résultat."""
        wrapped = code + "\nreturn '__OK__'"
        return self.luau(wrapped, datamodel, timeout)

    def console(self):
        return self.call('get_console_output', {})

    def play(self, start=True):
        return self.call('start_stop_play', {'is_start': start})

    def close(self):
        try:
            self.proc.kill()
        except Exception:
            pass

if __name__ == '__main__':
    mcp = StudioMCP()
    text, err = mcp.call('list_roblox_studios', {})
    mcp.close()