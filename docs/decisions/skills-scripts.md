# Pourquoi séparer les skills et les scripts ?

## Le contexte

L'agent Hermes a deux types de briques :
- Les **skills** : des capacités de l'agent (recherche web, audit NAS, contrôle Roblox…), écrites comme des modules que l'agent peut invoquer.
- Les **scripts** : des outils utilitaires autonomes (jev_route.py, roblox_mcp.py, audit-homelab.sh), exécutables en ligne de commande sans l'agent.

## Pourquoi les séparer ?

| Aspect | Skills | Scripts publics |
|--------|--------|-----------------|
| Rôle | Comportement de l'agent (ce qu'il sait faire) | Outils autonomes (ce qu'ils font) |
| Accès | Appelés par l'agent via son orchestrateur | Lancés directement (CLI, cron, CI) |
| Publication | Peuvent contenir de la logique sensible | Nettoyés, sans secrets, publiés sur GitHub |
| Test | Tests d'intégration avec l'agent | Tests unitaires isolés (dossier `tests/`) |

## Ce que ça apporte au projet

- Séparation claire des responsabilités (architecturalement sain).
- Les scripts publics sont réutilisables indépendamment de l'agent.
- La CI peut tester les scripts sans avoir besoin de l'agent entier.
