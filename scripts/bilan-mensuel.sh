#!/usr/bin/env bash
# bilan-mensuel.sh — résumé mensuel du monitoring NAS
# Lecture seule : lit /var/log/homelab-monitor.log et envoie un bilan sur Discord.
# Usage : bash bilan-mensuel.sh   (lancé par cron le 1er du mois à 9h)
# Variable requise : DISCORD_WEBHOOK_BILAN_URL

set -u

LOG="/var/log/homelab-monitor.log"
[ -f "$LOG" ] || { echo "Aucun log de monitoring trouvé : $LOG"; exit 0; }

now() { date '+%Y-%m-%d %H:%M:%S'; }

compter() {
  # Compte les occurrences d'un motif dans le log du mois courant.
  local motif="$1"
  local mois
  mois=$(date '+%Y-%m')
  grep "\[$mois" "$LOG" 2>/dev/null | grep -c "$motif" || true
}

total_verifications=$(compter "Début de la vérification")
hermes_ok=$(compter "✅ Hermes")
hermes_down=$(compter "❌ Hermes")
docker_ok=$(compter "✅ Docker")
docker_down=$(compter "❌ Docker")
tailscale_ok=$(compter "✅ Tailscale")
tailscale_down=$(compter "❌ Tailscale")
dashboard_ok=$(compter "✅ Dashboard web")
dashboard_down=$(compter "❌ Dashboard web")

total_services=$((hermes_ok + hermes_down + docker_ok + docker_down + tailscale_ok + tailscale_down + dashboard_ok + dashboard_down))
total_down=$((hermes_down + docker_down + tailscale_down + dashboard_down))

# Construit le message Discord
message="📊 **Bilan mensuel NAS — $(date '+%B %Y')**

Vérifications effectuées : $total_verifications
Services UP : $((total_services - total_down)) / $total_services
⚠️ Incidents (services DOWN) : $total_down

Détail :
• Hermes : $hermes_ok UP / $hermes_down DOWN
• Docker : $docker_ok UP / $docker_down DOWN
• Tailscale : $tailscale_ok UP / $tailscale_down DOWN
• Dashboard web : $dashboard_ok UP / $dashboard_down DOWN

Log complet : /var/log/homelab-monitor.log"

if [ -n "${DISCORD_WEBHOOK_BILAN_URL:-}" ]; then
  curl -s -X POST -H "Content-Type: application/json" \
    -d "{\"content\":\"$message\"}" \
    "$DISCORD_WEBHOOK_BILAN_URL" >/dev/null 2>&1 || echo "❌ Échec envoi Discord"
else
  echo "⚠️  DISCORD_WEBHOOK_BILAN_URL non définie — bilan non envoyé"
fi

echo "$(now) — Bilan mensuel généré ($total_down incident(s))"
