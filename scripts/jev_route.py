#!/usr/bin/env python3
"""
JEV Router — Choisit le bon profil Hermes pour une demande.

Usage:
    python jev_route.py "ta demande"

Profils autorisés: coding-agent | free-agent | fast-agent

Comportement:
    - Charge la clé API depuis un fichier .env (chemin surchargé via HERMES_ENV).
    - Valide strictement la réponse du modèle de routage.
    - En cas de réponse invalide ou de faible confiance, retombe sur free-agent
      (profil généraliste) et l'indique sur stderr.
Code de sortie:
    0 = routage effectué (y compris sur le profil de secours), 1 = erreur fatale (pas de clé API, pas d'argument).
"""

import os
import re
import sys

VALID_PROFILES = {"coding-agent", "free-agent", "fast-agent"}
DEFAULT_PROFILE = "free-agent"
MIN_CONFIDENCE = 0.6  # en dessous, on ne fait pas confiance au routage


def load_env(path: str) -> None:
    """Charge un fichier .env simple (KEY=value) dans os.environ.
    Ignore les commentaires (#) et les lignes vides."""
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            m = re.match(r"^([A-Za-z_][A-Za-z_0-9]*)=(.*)$", line)
            if m:
                os.environ.setdefault(m.group(1), m.group(2).strip("\"'"))


def get_api_key() -> str | None:
    return os.environ.get("OPENROUTER_API_KEY")


def route(user_request: str) -> tuple[str, float | None]:
    """Interroge le modèle de routage. Retourne (profil, confiance).
    Lève une exception en cas d'échec réseau/API."""
    from typesafe_sdk import TypeSafeClient  # import tardif : dépendance optionnelle

    client = TypeSafeClient(
        api_key=os.environ["OPENROUTER_API_KEY"],
        base_url="https://openrouter.ai/api",
    )
    res = client.system_one(
        model="jev-1.13",
        state=f"User request: {user_request}",
        questions={
            "route": {
                "type": "choice",
                "instructions": "Which Hermes agent profile should handle this request?",
                "criteria": {
                    "coding-agent": "Code tasks: writing scripts, debugging, refactoring, docker, git, APIs, automation",
                    "free-agent": "General tasks: analysis, writing, research, planning, questions, creative work",
                    "fast-agent": "Quick short answers: yes/no, simple lookup, one-liner, delegating to sub-agents",
                },
            }
        },
    )
    choice = res.answers["route"].choice
    conf = getattr(res.answers["route"], "confidence", None)
    return choice, conf


def safe_route(user_request: str) -> tuple[str, float | None, str]:
    """Routage protégé : valide le profil et la confiance, sinon fallback.
    Retourne (profil, confiance, statut) où statut ∈ {ok, fallback_profil,
    fallback_confiance, fallback_erreur}."""
    try:
        choice, conf = route(user_request)
    except Exception as e:  # noqa: BLE001 — toute erreur d'API doit déclencher le fallback
        print(f"⚠️ Routage impossible ({e}), fallback: {DEFAULT_PROFILE}", file=sys.stderr)
        return DEFAULT_PROFILE, None, "fallback_erreur"

    if choice not in VALID_PROFILES:
        print(f"⚠️ Profil inconnu « {choice} », fallback: {DEFAULT_PROFILE}", file=sys.stderr)
        return DEFAULT_PROFILE, conf, "fallback_profil"

    if conf is not None and conf < MIN_CONFIDENCE:
        print(f"⚠️ Confiance trop faible ({conf}), fallback: {DEFAULT_PROFILE}", file=sys.stderr)
        return DEFAULT_PROFILE, conf, "fallback_confiance"

    return choice, conf, "ok"


def main() -> int:
    load_env(os.environ.get("HERMES_ENV", os.path.expanduser("~/.hermes/.env")))

    if len(sys.argv) < 2:
        print('Usage: python jev_route.py "ta demande"', file=sys.stderr)
        return 1
    if not get_api_key():
        print("❌ OPENROUTER_API_KEY manquant (fichier .env ou variable d'environnement)", file=sys.stderr)
        return 1

    profile, conf, status = safe_route(" ".join(sys.argv[1:]))
    conf_str = f"{conf}" if conf is not None else "inconnue"
    print(f"{profile} (confiance: {conf_str})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
