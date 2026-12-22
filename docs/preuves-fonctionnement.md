# Preuves de fonctionnement — installation personnelle (anonymisées)

Ce document présente des extraits de ce qui tourne réellement chez moi (NAS local, PC à distance), **anonymisés** : aucune adresse IP réelle, aucun nom d'utilisateur, aucun token, aucun chemin personnel n'y figure. Il a pour but de montrer que le dépôt public reflète une installation qui fonctionne, pas seulement un code écrit pour GitHub.

## 1. CI GitHub Actions — 5 derniers runs

| Run ID | Résultat | Événement | Branche | Date (UTC) |
|--------|----------|-----------|---------|------------|
| 51154135564 | ✅ Vert | push | main | 2026-12-22T19:51 |
| 51152469568 | ✅ Vert | push | main | 2026-12-22T19:43 |
| 51144246658 | ✅ Vert | push | main | 2026-12-22T19:05 |
| 51141520912 | ✅ Vert | push | main | 2026-12-22T18:52 |
| 51140966267 | ❌ Rouge | push | main | 2026-12-22T18:50 |

Le run 51140966267 a échoué (problème de syntaxe `gitleaks.toml` corrigé depuis), les 4 suivants sont tous verts.
Chaque run exécute : tests unitaires (17 tests), scan de secrets (grep + gitleaks), vérification syntaxe des scripts Bash (`bash -n`).

Ces données sont publiques : onglet **Actions** du dépôt GitHub.

## 2. Surveillance 24/7 sur le NAS

### Ce qui est déployé

- Script : `/usr/local/bin/monitor-homelab.sh`
- Fréquence : toutes les 10 minutes (cron `*/10 * * * *`)
- Log : `/var/log/homelab-monitor.log`

### Services vérifiés à chaque passage

| Service | Statut type | Commentaire |
|---------|-------------|-------------|
| Hermes (processus) | ✅ Détecté | L'agent tourne en continu |
| Tailscale | ✅ Opérationnel | Accès distant fonctionne |
| Dashboard web (port 9119) | ⚠️ Variable | Parfois non répondant sur l'interface principale — non bloquant, l'agent continue de tourner |
| PM2 | ⚠️ Parfois absent | Selon l'environnement d'exécution du cron |
| Docker (conteneurs) | ⚠️ Parfois un conteneur arrêté | Exemple : `paperclip-avant-compose` |

Ce qui est honnête à dire : tout n'est pas vert à 100 % du temps. Le dashboard peut ne pas répondre sur l'interface écoutée par le script, et un conteneur Docker peut être arrêté. Ce n'est pas caché : c'est une limite réelle de l'installation, et le script la signale.

### Extrait de log (anonymisé)

```
=== Début de la vérification ===
⚠️  pm2 non installé
❌ Docker : conteneur(s) arrêté(s) : <nom-conteneur>
✅ Hermes : processus détecté
❌ Dashboard web : ne répond pas sur le port 9119
✅ Tailscale : opérationnel
=== Fin de la vérification ===
```

## 3. Tâche planifiée — bilan mensuel

- Script : `/usr/local/bin/bilan-mensuel.sh`
- Fréquence : le 1er de chaque mois à 9h (cron `0 9 1 * *`)
- Ce qu'il fait : lit le log de monitoring, compte les incidents ok/down par service, envoie un résumé sur un salon Discord dédié

Exemple de sortie générée :
```
2026-12-22 20:44:41 — Bilan mensuel généré (24 incident(s))
```

## 4. Ce qui n'est PAS dans ce dépôt (privé, volontairement)

- La configuration réelle de Hermes (tokens, clés API, auth)
- Le vault Obsidian (mémoire longue, notes personnelles)
- Les IPs Tailscale réelles et les noms des appareils
- Les webhooks Discord réels

## 5. Limites connues de l'installation

1. Les tests unitaires simulent les appels externes (pas de réseau, pas de SSH) : ils prouvent que le code est correct, pas que l'installation entière fonctionne en conditions réelles.
2. Le dashboard Hermes peut ne pas répondre sur l'interface écoutée par le script de monitoring — l'agent continue néanmoins de tourner.
3. Certaines vérifications (PM2, Docker) dépendent des droits de l'utilisateur qui exécute le cron.

Ces limites sont documentées dans `docs/technical.md` et sont assumées.