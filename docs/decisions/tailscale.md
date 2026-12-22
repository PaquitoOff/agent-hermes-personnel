# Pourquoi Tailscale plutôt qu'une exposition directe sur Internet ?

## Le contexte

L'agent doit contrôler des appareils distants (PC gaming, Lenovo, téléphone) via SSH. Il faut donc accéder à ces machines depuis le NAS, sans les exposer publiquement.

## Pourquoi Tailscale plutôt qu'une ouverture de ports ?

| Solution | Pourquoi pas |
|----------|-------------|
| Ouvrir des ports sur la box (port forwarding) | Exposé sur Internet, risque d'attaque, besoin d'une IP fixe ou DynDNS |
| VPN classique (OpenVPN, WireGuard manuel) | Configuration complexe, gestion des clés à la main |
| **Tailscale** | ✅ Réseau privé maillé, chiffré, NAT traversal automatique, pas d'ouverture de ports |

## Ce que ça apporte au projet

- Connexion SSH sécurisée vers tous mes appareils, comme s'ils étaient sur le même réseau local.
- Aucun port ouvert sur Internet : surface d'attaque réduite.
- Chaque appareil a une IP Tailscale stable (`100.x.x.x`, anonymisée dans ce dépôt).

## Limite assumée

Dépendance à l'infrastructure Tailscale (coordination des clés). Si le service est indisponible, les nouveaux appareils ne peuvent pas rejoindre le réseau, mais les connexions existantes persistent.
