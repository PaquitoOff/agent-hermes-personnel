# CONTRIBUTING.md

Bienvenue dans ce dépôt. Voici comment y contribuer (ou s'en inspirer pour un projet similaire).

## 🎯 Objectif du dépôt

Ce dépôt contient les **scripts publics** de mon agent IA personnel (Hermes Agent) déployé 24/7 sur un NAS. Il sert de démonstration technique pour mon parcours STI2D SIN et ma candidature en BUT Informatique via Parcoursup.

Le cœur de l'agent (config, clés, vault Obsidian, IPs réelles) n'est **pas** publié.

## 📜 Règles d'or

1. **Zéro secret publié** : jamais de mot de passe, clé API, token, IP Tailscale ou nom d'utilisateur réel dans un commit.
2. **Anonymiser avant de partager** : tout rapport d'audit (`audit-homelab.sh`) doit passer par la fonction d'anonymisation avant publication.
3. **Tests avant push** : `python3 tests/test_*.py` et `bash -n scripts/*.sh` doivent passer.
4. **Un changement à la fois** : un commit = une modification claire et documentée.

## 🚀 Comment proposer une modification

1. Ouvrez une issue pour décrire ce que vous voulez changer/ajouter.
2. Créez une branche à partir de `main`.
3. Faites vos modifications, ajoutez les tests si c'est un script.
4. Ouvrez une Pull Request et décrivez le changement.

## 📄 Licence

MIT — voir [LICENSE](LICENSE).
