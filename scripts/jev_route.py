#!/usr/bin/env python3
"""
JEV Router - Choisit le bon profil Hermes pour une demande.
Usage: python jev_route.py "ta demande"
Profils: coding-agent | free-agent | fast-agent
"""

import os, re, sys

# Chargement du fichier d'environnement (clé API)
env_path = "/root/.hermes/.env"
if os.path.exists(env_path):
    with open(env_path) as f:
        for line in f:
            m = re.match(r'^([A-Za-z_0-9]+)=(.*)$', line.strip())
            if m:
                k, v = m.group(1), m.group(2).strip('"\'')
                os.environ[k] = v

api_key = os.environ.get("OPENROUTER_API_KEY")
if not api_key:
    print("❌ OPENROUTER_API_KEY manquant dans le fichier .env", file=sys.stderr)
    sys.exit(1)

try:
    from typesafe_sdk import TypeSafeClient
except ImportError:
    print("❌ typesafe_sdk non installé. Lance: pip install typesafe-sdk", file=sys.stderr)
    sys.exit(1)

if len(sys.argv) < 2:
    print('Usage: python jev_route.py "ta demande"', file=sys.stderr)
    sys.exit(1)

user_request = " ".join(sys.argv[1:])

client = TypeSafeClient(api_key=api_key, base_url="https://openrouter.ai/api")

try:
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
                    "fast-agent": "Quick short answers: yes/no, simple lookup, one-liner, delegating to sub-agents"
                }
            }
        }
    )
    choice = res.answers["route"].choice
    conf = getattr(res.answers["route"], "confidence", None)
    print(f"{choice} (confiance: {conf})")
except Exception as e:
    print(f"❌ Erreur JEV: {e}", file=sys.stderr)
    sys.exit(1)