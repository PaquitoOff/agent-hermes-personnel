#!/usr/bin/env python3
"""Tests unitaires de jev_route.py — sans réseau, sans clé API.

Lancement: python3 tests/test_jev_route.py  (ou: pytest tests/)"""

import importlib.util
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("jev_route", REPO / "scripts" / "jev_route.py")
assert spec and spec.loader
jev = importlib.util.module_from_spec(spec)
spec.loader.exec_module(jev)

PASS = 0
FAIL = 0


def check(name: str, cond: bool) -> None:
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  ✅ {name}")
    else:
        FAIL += 1
        print(f"  ❌ {name}")


# ---------- load_env ----------

def test_load_env():
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".env", delete=False) as f:
        f.write("# commentaire\nAPI_KEY=test123\nEMPTY=\nINVALID LIGNE\nQUOTED=\"abc\"\n")
        path = f.name
    os.environ.pop("API_KEY", None)
    os.environ.pop("QUOTED", None)
    jev.load_env(path)
    check("clé simple chargée", os.environ.get("API_KEY") == "test123")
    check("ligne invalide ignorée", "INVALID" not in " ".join(os.environ))
    check("guillemets retirés", os.environ.get("QUOTED") == "abc")
    os.unlink(path)


def test_load_env_absent():
    before = dict(os.environ)
    jev.load_env("/chemin/inexistant/.env")
    check("fichier absent = sans effet", os.environ == before)


# ---------- validation des profils ----------

def test_safe_route_profil_invalide(monkey_return=("super-agent", 0.9)):
    """Le modèle répond n'importe quoi → fallback free-agent."""
    jev.route = lambda req: monkey_return
    profile, conf, status = jev.safe_route("coucou")
    check("profil invalide → free-agent", profile == "free-agent" and status == "fallback_profil")


def test_safe_route_confiance_faible():
    """Confiance 0.3 < 0.6 → fallback."""
    jev.route = lambda req: ("coding-agent", 0.3)
    profile, conf, status = jev.safe_route("coucou")
    check("confiance faible → fallback", profile == "free-agent" and status == "fallback_confiance")


def test_safe_route_confiance_inconnue():
    """Confiance None → on accepte le routage (pas d'info = pas de rejet)."""
    jev.route = lambda req: ("fast-agent", None)
    profile, conf, status = jev.safe_route("coucou")
    check("confiance inconnue acceptée", profile == "fast-agent" and status == "ok")


def test_safe_route_valide():
    """Cas nominal : profil valide + confiance haute."""
    jev.route = lambda req: ("coding-agent", 0.95)
    profile, conf, status = jev.safe_route("écris-moi un script")
    check("routage nominal OK", profile == "coding-agent" and status == "ok")


def test_safe_route_erreur_api():
    """L'API plante → fallback sans crash."""
    def boom(req):
        raise ConnectionError("API down")
    jev.route = boom
    profile, conf, status = jev.safe_route("coucou")
    check("erreur API → fallback", profile == "free-agent" and status == "fallback_erreur")


# ---------- CLI ----------

def test_cli_sans_argument():
    import subprocess
    r = subprocess.run([sys.executable, str(REPO / "scripts" / "jev_route.py")],
                        capture_output=True, text=True, env={**os.environ, "HERMES_ENV": "/dev/null"})
    check("CLI sans argument → exit 1 + usage", r.returncode == 1 and "Usage" in r.stderr)


if __name__ == "__main__":
    print("load_env:")
    test_load_env(); test_load_env_absent()
    print("routage:")
    test_safe_route_profil_invalide(); test_safe_route_confiance_faible()
    test_safe_route_confiance_inconnue(); test_safe_route_valide(); test_safe_route_erreur_api()
    print("CLI:")
    test_cli_sans_argument()
    print(f"\n{PASS} réussis, {FAIL} échoués")
    sys.exit(1 if FAIL else 0)
