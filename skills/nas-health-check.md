---
name: nas-health-check
category: devops
description: Auditer le NAS et rédiger son rapport de santé.
---
# Tour de santé NAS — audit hebdomadaire

## Déclencheur
Utiliser pour tout audit système récurrent du NAS : vérification des conteneurs, disques, logs, services gateway et backups, puis rédaction d'un rapport. S'applique au check hebdomadaire et aux audits à la demande.

## Règles toujours actives
- Rapport en français simple, sans charabia technique. Si un terme technique est inévitable, l'expliquer en une phrase.
- Formater chaque constat comme [OK], [OK à surveiller] ou [PROPOSITION].
- Une seule proposition à la fois ; attendre la validation de l'utilisateur avant d'agir.
- Jamais de clés API, tokens, mots de passe ou secrets en clair — les remplacer par [REDACTED].
- Sauvegarder le rapport complet dans le vault Obsidian sous NAS/.
- Poster le rapport en commentaire sur l'issue Paperclip assignée quand possible.

## Procédure (dans l'ordre)
1. Lister tous les conteneurs : `docker ps -a --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"`
2. Vérifier l'espace disque : `df -h`
3. Vérifier les services : `pm2 status` et `systemctl list-units --type=service --state=running | grep -iE "hermes|gateway|paperclip|omniroute"`
4. Vérifier les processus Hermes : `ps aux | grep -iE "hermes|gateway" | grep -v grep`
5. Lire l'environnement Paperclip : `cat /root/docker/paperclip/data/instances/default/.env`
6. Lire les logs de chaque conteneur : `docker logs <nom> --tail 15` (veilleur, paperclip, webdav)
7. Vérifier les erreurs système : `journalctl --since "24 hours ago" -p err --no-pager | head -30`
8. Vérifier les erreurs des services Hermes : `journalctl -u hermes-gateway --since "24 hours ago" --no-pager | grep -iE "err|fail|crit"` et idem pour hermes-dashboard
9. Tester les endpoints gateway : curl sur 8642 (gateway Hermes), 9119 (dashboard), 20128 (omniroute), 3101/api/health (paperclip API)
10. Vérifier Docker : `docker system df` et `lsblk -o NAME,SIZE,TYPE,MOUNTPOINT`
11. Vérifier les backups : lister le répertoire de backups et confirmer qu'un backup récent existe
12. Rédiger le rapport au format standard ci-dessous
13. Sauvegarder le rapport dans le vault Obsidian
14. Poster le commentaire sur l'issue Paperclip

## Pièges
- L'API Paperclip rejette les écritures inter-issues (commentaires sur une issue) sans un `$PAPERCLIP_RUN_ID` valide dans l'en-tête `X-Paperclip-Run-Id`. Si le run ID n'est pas disponible ou rejeté, ne pas insister : créer une nouvelle issue contenant le livrable complet.
- Le fichier .env masque les secrets avec `***` ; lire la variable d'environnement `$PAPERCLIP_API_KEY` depuis le shell plutôt que le .env.
- L'hôte `172.17.0.1` n'est pas autorisé par l'instance Paperclip pour les appels API — utiliser `localhost` ou `127.0.0.1`.
- Un conteneur arrêté (Exited 0, plusieurs semaines) est un résidu, pas une panne : le marquer [OK à surveiller] et proposer le nettoyage seulement après validation utilisateur.
- Les erreurs Telegram du gateway Hermes (Bad Gateway, timeouts) sont des problèmes réseau transitoires ; le gateway se reconnecte seul. Les marquer [OK à surveiller], pas [PROPOSITION], sauf demande explicite.

## Format du rapport
Sections : CONTAINERS, DISQUES, LOGS, GATEWAY HERMES, BACKUPS.
Chaque constat : niveau ([OK] / [OK à surveiller] / [PROPOSITION]) + description + commande exacte si applicable.
Terminer par la/les proposition(s), marquée(s) « À valider par l'utilisateur ».

## Fichiers de support
Aucun pour l'instant.
