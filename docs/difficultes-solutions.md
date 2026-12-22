# Difficultés rencontrées et solutions apportées

Ce document liste les problèmes concrets rencontrés pendant le développement de l'agent et de son dépôt public, et comment chacun a été résolu. Il a pour but de montrer que le projet n'est pas une démonstration lisse : il y a eu des erreurs, des incohérences, et des corrections.

## 1. Format invalide de `gitleaks.toml`

**Problème :** Le fichier contenait une section `[[allowlist]]` qui n'est pas valide en TOML (un tableau au lieu d'une table). La CI échouait à chaque run sur l'étape de lecture du fichier de config.

**Solution :** Suppression de la section `[[allowlist]]`, conservation des 3 règles `[[rules]]` (IP privée, clé API, mot de passe). Re-push et CI verte.

**Leçon :** Toujours valider la syntaxe d'un fichier de config avant de l'intégrer à une CI automatisée.

## 2. Doublons dans le crontab du NAS

**Problème :** L'ajout du script de monitoring et de ses variables d'environnement au crontab créait des doublons à chaque modification (même ligne répétée plusieurs fois).

**Solution :** Nettoyage avec `grep -v` avant réinjection, pour n'avoir qu'une seule occurrence de chaque ligne.

**Leçon :** Un crontab modifié par script doit être idempotent : nettoyer avant d'ajouter.

## 3. Dashboard Hermes parfois non joignable

**Problème :** Le script de monitoring détectait le dashboard comme "down" sur `127.0.0.1:9119`, alors que l'agent continuait de tourner. L'alerte était faussement alarmante.

**Solution :** Accepté comme une limite connue, documentée dans `docs/preuves-fonctionnement.md`. Le dashboard peut écouter sur une autre interface ; l'agent lui fonctionne indépendamment.

**Leçon :** Une vérification de santé ne doit pas confondre "interface d'écoute" et "service vivant". Une alerte doit être confirmée avant d'être considérée comme un incident.

## 4. Anonymisation des rapports d'audit

**Problème :** Le script `audit-homelab.sh` contenait une fonction `anonymize()` mais ne l'appelait jamais. Un rapport généré contenait donc le nom de la machine, l'utilisateur, des adresses IP et des chemins réels.

**Solution :** Ajout de l'appel `anonymize "$OUT"` à la fin du script, pour générer automatiquement une version anonymisée à côté du rapport brut.

**Leçon :** Une fonction de sécurité qui n'est pas appelée n'existe pas. Toujours tester le chemin complet, pas juste la présence du code.

## 5. Incohérence Discord / Telegram dans la présentation

**Problème :** Le README présentait surtout Discord comme canal de pilotage, alors que la documentation technique mentionnait Discord et Telegram.

**Solution :** Mise à jour du README pour présenter Discord comme canal principal et Telegram en complément, cohérent avec la doc technique.

**Leçon :** La documentation publique doit décrire fidèlement ce qui existe, pas ce qui est prévu. Une incohérence mineure nuit à la crédibilité du projet.

## 6. Gitleaks annoncé mais pas intégré

**Problème :** La documentation CI et le CHANGELOG présentaient gitleaks comme "envisagé" ou "amélioration à venir", alors qu'il était déjà présent dans le workflow.

**Solution :** Réécriture de `docs/ci.md` pour décrire gitleaks comme déjà intégré (deux couches : scan par motifs + gitleaks-action). Mise à jour du CHANGELOG pour retirer ces items de "À venir".

**Leçon :** Ne pas annoncer comme futur ce qui est déjà fait. L'honnêteté sur l'état réel du projet est plus importante que l'aspect "complet".

## 7. Code de sortie incohérent du routeur IA

**Problème :** La docstring de `jev_route.py` disait que le code 1 était retourné même quand le profil de secours était affiché, ce qui était faux : le code 0 est retourné tant qu'un profil (même de secours) est choisi.

**Solution :** Correction de la docstring pour refléter le comportement réel : code 0 = routage effectué (y compris sur le profil de secours), code 1 = erreur fatale uniquement.

**Leçon :** La documentation doit décrire le code réel, pas ce qu'on aimerait qu'il fasse. Un jury lira le code et la doc en parallèle.

## Statut

Tous ces points sont corrigés et poussés sur le dépôt public. Aucun n'est masqué : ils font partie de l'honnêteté du projet.