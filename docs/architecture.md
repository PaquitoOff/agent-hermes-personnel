# Architecture de l'agent

## Vue d'ensemble

```
┌─────────────────────────── Internet ───────────────────────────┐
│                                                                │
│  Discord ──────────┐          ┌──────── Telegram               │
└────────────────────┼──────────┼────────────────────────────────┘
                     │          │
                     ▼          ▼
              ┌──────────────────────┐
              │   Passerelle (API)   │
              └──────────┬───────────┘
                         │
                         ▼
              ┌──────────────────────┐        ┌──────────────────┐
              │    Hermes Agent      │◄──────►│  Vault Obsidian  │
              │  (sur le NAS, 24/7)  │        │  (mémoire longue)│
              └──┬─────────┬─────────┘        └──────────────────┘
                 │         │
       SSH/Tailscale      Cron (tâches planifiées)
                 │         │
        ┌────────▼───┐ ┌───▼────────────┐
        │  PC gaming │ │  Sous-agents   │
        │ (Windows)  │ │  (veille, etc.)│
        └────────────┘ └────────────────┘
```

## Composants

- **Hermes Agent** : le cœur. Tourne en continu sur le NAS (Debian/OMV). Reçoit les demandes via la passerelle, exécute des outils (terminal, web, navigateur, fichiers).
- **Passerelle** : fait le lien entre les plateformes (Discord, Telegram) et l'agent.
- **Vault Obsidian** : dossier de notes branché sur l'agent. Il y enregistre ses rapports, recherches et souvenirs → mémoire longue.
- **SSH via Tailscale** : réseau privé entre tous mes appareils. L'agent peut se connecter au PC gaming (Windows) pour lancer des commandes, contrôler Roblox Studio, etc.
- **Cron** : tâches planifiées (audits du NAS, veilles) qui tournent sans moi et dont les résultats arrivent sur Discord.
- **Sous-agents** : pour les gros travaux, l'agent peut dispatcher des tâches à des agents fils en parallèle.

## Pourquoi cette architecture

- 🏠 **Tout est chez moi** : aucune dépendance à un service tiers pour le cœur (l'IA tourne via des API de modèles, mais le contrôle reste local).
- 🔐 **OPSEC** : réseau privé Tailscale, pas de port ouvert sur Internet, secrets jamais en clair dans le code publié.
- 🔄 **Résilience** : le NAS tourne 24/7, l'agent survit aux redémarrages.