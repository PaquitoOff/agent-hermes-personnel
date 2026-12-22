# Documentation technique

## Le stack en détail

| Brique | Technologie | Rôle |
|--------|-------------|------|
| Agent | [Hermes Agent](https://hermes-agent.nousresearch.com/docs) (Nous Research) | Cœur : raisonnement, outils, mémoire |
| OS serveur | Debian / OMV sur NAS | Hôte 24/7 |
| Messagerie | Discord + Telegram | Interface principale |
| Réseau privé | Tailscale | SSH vers PC gaming, Lenovo, téléphone |
| Mémoire longue | Vault Obsidian (fichiers Markdown) | Rapports, recherches, journal |
| Planification | Cron Hermes | Tâches autonomes → notifications Discord |
| Routage IA | jev_route.py (OpenRouter) | Choix du profil selon la demande |
| Jeu | Roblox Studio MCP | Édition Luau à distance |

### Version des outils utilisés

| Brique | Outil | Version |
|--------|-------|---------|
| Agent | Hermes Agent (Nous Research) | dernière, 24/7 sur NAS |
| OS serveur | Debian / OMV sur NAS | — |
| Langage | Python 3.10+ / Bash | runner Ubuntu (GitHub Actions) |
| SDK Python | typesafe-sdk | pour jev_route.py |
| Tests | unittest standard | 17 tests, sans réseau |
| CI | GitHub Actions | ubuntu-latest |

## Description des scripts

### `scripts/jev_route.py`
Routeur intelligent : envoie la demande à un petit modèle de routage (jev-1.13 via OpenRouter) qui choisit le profil d'agent adapté — `coding-agent` (code), `free-agent` (général), `fast-agent` (réponses courtes).

- Entrée : la demande de l'utilisateur en argument
- Sortie : le profil recommandé + un score de confiance
- Dépendance : `typesafe-sdk`, clé `OPENROUTER_API_KEY` dans `.env` (jamais commitée)

**Sécurité du routage (v0.2)** : le profil retourné est validé contre une liste blanche ; si le modèle répond n'importe quoi, si sa confiance est < 0,6 ou si l'API est injoignable, le script retombe sur `free-agent` (généraliste) et l'indique sur stderr. Le chemin du `.env` est surchargeable via la variable `HERMES_ENV` (plus de chemin codé en dur obligatoire).

### `scripts/roblox_mcp.py`
Pilote Roblox Studio **à distance** : l'agent tourne sur le NAS (Linux) et pilote Studio installé sur le PC gaming (Windows) via SSH. Le protocole MCP (Model Context Protocol) transite dans le tunnel SSH.

Fonctions principales :
- `call(tool, args)` — appelle n'importe quel tool MCP
- `luau(code)` — exécute du code Luau dans Studio
- `play()` / `console()` — lance le jeu / lit la console

**Robustesse du transport (v0.2)** : plus aucun `sleep()` fixe — l'initialisation attend réellement la réponse `initialize` du serveur MCP (timeout 15 s). Les réponses sont indexées par leur id de requête : même si le serveur répond dans le désordre, chaque appel récupère la bonne réponse. Timeouts explicites sur chaque appel (25 s par défaut), vérification de la connexion SSH (`ConnectTimeout`), fermeture propre (SIGTERM puis kill en dernier recours).

### `scripts/audit-homelab.sh`
Audit **lecture seule** d'une machine Linux : CPU, RAM (barrettes, capacité max), stockage (SMART, usure eMMC), GPU, réseau, batterie, températures, ports ouverts, services (Docker, pm2, Tailscale). Fonctionne sur Debian, Ubuntu, Arch, Void et clé USB live. Résultat : un rapport texte horodaté.

⚠️ **OPSEC** : le rapport peut contenir des données sensibles (interfaces réseau, ports ouverts, processus, appareils Tailscale). Une fonction de nettoyage/anonymisation doit être appliquée avant toute publication ou transmission — prévue à court terme (voir CHANGELOG).

## Choix de sécurité (OPSEC)

1. **Secrets jamais commités** : la CI vérifie automatiquement qu'aucune IP Tailscale (masque `100.x.x.x`) ni clé n'est poussée.
2. **Réseau privé** : aucun port ouvert sur Internet, tout passe par Tailscale.
3. **Principe du moindre privilège** : l'agent demande validation avant toute action sensible.
4. **Séparation public/privé** : ce dépôt ne contient que les scripts nettoyés ; la config réelle, le vault et les credentials restent sur le NAS.

## Limites connues

- `jev_route.py` et `roblox_mcp.py` sont liés à mon environnement (chemins, machine distante) : ils sont publiés à titre d'exemple et de démonstration.
- Les tests unitaires (tests/) couvrent le routage et le transport MCP sans réseau ; les scripts restent liés à mon environnement (chemins, machine distante) et sont publiés à titre d'exemple.