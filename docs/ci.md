# CI — GitHub Actions

## Ce que fait le workflow (`.github/workflows/tests.yml`)

À chaque push ou pull request sur `main` :

1. **Syntaxe Python** — `python3 -m py_compile` sur `jev_route.py` et `roblox_mcp.py` (Python 3.10+, celui du runner ubuntu-latest).
2. **Syntaxe Bash** — `bash -n` sur `audit-homelab.sh` (Bash du runner).
3. **Présence du README** — simple sanity check.
4. **Tests unitaires** — exécution de `tests/test_jev_route.py` (10 tests) et `tests/test_roblox_mcp.py` (7 tests), sans réseau, sans SSH, sans clé API.
5. **Scan anti-secrets** — recherche de motifs d'adresses IP privées (type mesh VPN), d'identifiants et de clés API longues. Le dossier `.github` est exclu (le workflow contient lui-même le motif de détection).

## En cas d'échec

Un ❌ rouge apparaît sur la page du dépôt et dans le commit. Le détail est visible dans l'onglet **Actions** → clic sur le run → job `lint`. Chaque étape affiche sa sortie complète.

## Scan de secrets dans la CI

Le workflow inclut deux couches de protection :

1. **Scan par motifs** — recherche d'adresses IP privées, de mots de passe et de clés API en clair (le dossier `.github` est exclu car le workflow contient lui-même le motif d'exemple).
2. **Gitleaks** — étape `gitleaks/gitleaks-action@v2` avec règles personnalisées (`gitleaks.toml`) pour détecter IP privées, clés API et mots de passe hardcodés.

Ces deux scans se complètent : le grep attrape les motifs évidents, gitleaks ajoute un scan plus complet de l'historique et des fichiers.

## Badge

![ état des tests](https://github.com/PaquitoOff/agent-hermes-personnel/actions/workflows/tests.yml/badge.svg)

Le badge sur le README reflète le dernier run de la branche `main`.
