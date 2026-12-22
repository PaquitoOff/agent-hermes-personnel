# Journal des modifications

## v0.2.0 — Consolidation (scripts robustes + tests + CI complète)

- `scripts/jev_route.py` : validation stricte des profils (liste blanche), score de confiance exploité (fallback sous 0,6), gestion d'erreurs propre, chemin `.env` surchargeable via `HERMES_ENV`
- `scripts/roblox_mcp.py` : initialisation par échange réel (fini les `sleep()` fixes), réponses indexées par id (aucun appel perdu), timeouts explicites, vérification connexion SSH (`ConnectTimeout`), fermeture propre (terminate puis kill)
- `tests/` : 17 tests unitaires sans réseau ni SSH (validation routage, fallback, transport MCP, timeouts, fermeture)
- CI : exécution des tests unitaires + scan anti-secrets (exclusion de `.github` qui contient le motif)
- `docs/technical.md` — documentation technique détaillée (stack, scripts, sécurité, limites)
- `docs/ci.md` — ce que teste exactement la CI et ses limites
- `requirements.txt` — dépendances clarifiées (typesafe-sdk uniquement pour jev_route)
- README : badge CI, licence MIT, installation, tests
- LICENSE MIT (remplace « usage personnel »)

## v0.1.0 — Publication initiale

- Scripts publics séparés des secrets (aucun mot de passe, IP ou token publié)
- `scripts/jev_route.py` — routeur de demandes vers le bon profil de l'agent
- `scripts/roblox_mcp.py` — contrôle de Roblox Studio à distance via SSH
- `scripts/audit-homelab.sh` — audit matériel et logiciel d'une machine (lecture seule)
- `docs/architecture.md` — schéma de l'architecture de l'agent
- `skills/README.md` — aperçu des skills custom (nas-health-check, multi-device, etc.)
- `README.md` — présentation du projet

## À venir

- Fonction de nettoyage des rapports d'audit avant publication (anonymisation interfaces réseau, ports, processus)
- gitleaks dans la CI pour un scan de secrets plus complet
- Monitoring 24/7 documenté des services
- Bilan mensuel automatisé de l'agent
