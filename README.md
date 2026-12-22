# 🤖 Mon agent personnel — Hermes Agent

Un agent IA personnel déployé en continu sur mon NAS, piloté depuis Discord, avec contrôle à distance de mes appareils, tâches automatisées et compétences personnalisées.

## Qu'est-ce que c'est ?

Un agent autonome (Hermes Agent, Nous Research) qui tourne 24/7 sur mon NAS et me parle principalement via Discord. Il peut :

- 💬 répondre à des questions, rechercher sur le web, résumer des sujets
- 🔧 exécuter des commandes sur mes appareils (PC, téléphone) via SSH/Tailscale
- ⏰ lancer des tâches planifiées et me notifier sur Discord
- 🗂️ se souvenir des choses dans un vault Obsidian (mémoire longue)
- 🎮 contrôler Roblox Studio à distance via MCP pour des projets de jeu
- 🛠️ gérer ses propres compétences ("skills") que j'ai écrites moi-même

## Pourquoi ce projet

Je suis en STI2D option SIN et je vise un BUT Informatique. Cet agent est mon projet perso principal : c'est lui qui m'a fait apprendre le Linux, le réseau, l'automatisation et l'organisation d'un projet technique du début à la fin.

## Ce qui est dans ce dépôt

Ce dépôt contient uniquement les **scripts publics** (nettoyés, sans secrets ni infos personnelles) :

- `scripts/jev_route.py` — routeur de demandes vers le bon profil de l'agent
- `scripts/roblox_mcp.py` — pilote Roblox Studio à distance via SSH
- `scripts/audit-homelab.sh` — audit complet d'une machine (lecture seule)

Le cœur de l'agent (Hermes Agent, config, vault, auth, mémoire) n'est pas publié ici car il contient des données personnelles et des clés d'accès.

## Comment c'est organisé

```
.
├── README.md
├── scripts/                # scripts publics (nettoyés)
├── skills/                 # aperçu de mes skills custom (sans secrets)
└── docs/                   # schéma d'architecture
```

## Licence

Usage personnel / pédagogique.