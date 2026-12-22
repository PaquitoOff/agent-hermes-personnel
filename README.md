# 🤖 Mon agent personnel — Hermes Agent

Un agent IA personnel déployé en continu sur mon NAS, piloté depuis Discord, avec contrôle à distance de mes appareils, tâches automatisées et compétences personnalisées.

[![Tests](https://github.com/PaquitoOff/agent-hermes-personnel/actions/workflows/tests.yml/badge.svg)](https://github.com/PaquitoOff/agent-hermes-personnel/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Licence](https://img.shields.io/badge/licence-MIT-green)

## Qu'est-ce que c'est ?

Un agent autonome ([Hermes Agent](https://hermes-agent.nousresearch.com/docs), Nous Research) qui tourne 24/7 sur mon NAS et me parle principalement via Discord (et Telegram en complément). Il peut :

- 💬 répondre à des questions, rechercher sur le web, résumer des sujets
- 🔧 exécuter des commandes sur mes appareils (PC, téléphone) via SSH/Tailscale
- ⏰ lance des tâches planifiées et me notifie sur Discord et Telegram
- 🗂️ se souvenir des choses dans un vault Obsidian (mémoire longue)
- 🎮 contrôler Roblox Studio à distance via MCP pour des projets de jeu
- 🛠️ gérer ses propres compétences ("skills") que j'ai écrites moi-même

## Pourquoi ce projet

Je suis en STI2D option SIN et je vise un BUT Informatique. Cet agent est mon projet perso principal : c'est lui qui m'a fait apprendre le Linux, le réseau, l'automatisation et l'organisation d'un projet technique du début à la fin.

## Ce qui est dans ce dépôt

Ce dépôt contient uniquement les **scripts publics** (nettoyés, sans secrets ni infos personnelles) :

- `scripts/jev_route.py` — routeur de demandes vers le bon profil de l'agent (validation stricte + profil de secours)
- `scripts/roblox_mcp.py` — pilote Roblox Studio à distance via SSH (timeout, réponses indexées par id, fermeture propre)
- `scripts/audit-homelab.sh` — audit complet d'une machine en lecture seule
- `tests/` — tests unitaires (10 sur le routeur, 7 sur le client MCP), sans réseau ni SSH
- `docs/technical.md` — documentation technique détaillée (stack, scripts, sécurité, limites)
- `docs/architecture.md` — schéma d'architecture
- `skills/` — aperçu de mes skills custom (sans secrets)

Le cœur de l'agent (Hermes Agent, config, vault, auth, mémoire) n'est pas publié ici car il contient des données personnelles et des clés d'accès.

## Installation et tests

```bash
pip install -r requirements.txt   # seulement pour jev_route.py
python3 tests/test_jev_route.py   # 10 tests, sans réseau
python3 tests/test_roblox_mcp.py  # 7 tests, sans SSH
```

Les tests ne requièrent ni clé API ni machine distante : les appels externes sont simulés.

## Comment c'est organisé

```
.
├── README.md
├── LICENSE                  # MIT
├── CHANGELOG.md             # journal des modifications
├── requirements.txt
├── scripts/                 # scripts publics (nettoyés)
├── tests/                   # tests unitaires
├── skills/                  # aperçu de mes skills custom (sans secrets)
├── docs/                    # architecture + doc technique
└── .github/workflows/       # CI GitHub Actions
```

## Licence

MIT — voir [LICENSE](LICENSE).
