#!/usr/bin/env bash
# monitor-homelab.sh — surveillance légère des services 24/7 sur le NAS
# Lecture seule : ne modifie rien, vérifie et alerte si un service est down.
# Usage : bash monitor-homelab.sh   (lancé par cron toutes les 10 min)
# Résultat : log dans /var/log/homelab-monitor.log (ou ~/ si pas de droit)

set -u

LOG="/var/log/homelab-monitor.log"
[ -w "$(dirname "$LOG")" 2>/dev/null ] || LOG="$HOME/homelab-monitor.log"

now() { date '+%Y-%m-%d %H:%M:%S'; }
log() { echo "[$(now)] $1" | tee -a "$LOG"; }

alerte_discord() {
  # Envoie une alerte sur Discord si un webhook est configuré.
  # Variable d'attente : DISCORD_WEBHOOK_URL (à définir dans l'env ou le cron).
  local msg="$1"
  if [ -n "${DISCORD_WEBHOOK_URL:-}" ]; then
    curl -s -X POST -H "Content-Type: application/json" \
      -d "{\"content\":\"🚨 **Alerte NAS**\n$msg\"}" \
      "$DISCORD_WEBHOOK_URL" >/dev/null 2>&1 || true
  fi
}

check_pm2() {
  if command -v pm2 >/dev/null 2>&1; then
    local down
    down=$(pm2 list 2>/dev/null | grep -c "stopped\|errored" || true)
    if [ "$down" -gt 0 ] 2>/dev/null; then
      log "❌ PM2 : $down processus arrêté(s) ou en erreur"
      alerte_discord "$down processus PM2 arrêté(s) ou en erreur sur le NAS"
    else
      log "✅ PM2 : tous les processus sont online"
    fi
  else
    log "⚠️  pm2 non installé"
  fi
}

check_docker() {
  if command -v docker >/dev/null 2>&1; then
    local down
    down=$(docker ps --filter "status=exited" --filter "status=dead" --format "{{.Names}}" 2>/dev/null | wc -l)
    if [ "$down" -gt 0 ] 2>/dev/null; then
      local noms
      noms=$(docker ps --filter "status=exited" --filter "status=dead" --format "{{.Names}}" 2>/dev/null | tr '\n' ' ')
      log "❌ Docker : conteneur(s) arrêté(s) : $noms"
      alerte_discord "Conteneur(s) Docker arrêté(s) : $noms"
    else
      log "✅ Docker : tous les conteneurs tournent"
    fi
  else
    log "⚠️  docker non installé"
  fi
}

check_hermes() {
  if pgrep -f "hermes" >/dev/null 2>&1; then
    log "✅ Hermes : processus détecté"
  else
    log "❌ Hermes : aucun processus détecté"
    alerte_discord "Aucun processus Hermes détecté sur le NAS"
  fi
}

check_dashboard() {
  # Le dashboard peut écouter sur 127.0.0.1 OU sur l'IP Tailscale (pas les deux).
  # On teste localhost, puis l'IP Tailscale si localhost échoue.
  if command -v curl >/dev/null 2>&1; then
    local ok=0
    for host in 127.0.0.1 "$(tailscale ip -4 2>/dev/null | head -1)"; do
      [ -z "$host" ] && continue
      if curl -s -o /dev/null -w "%{http_code}" "http://${host}:9119" 2>/dev/null | grep -qE "200|301|302|401"; then
        log "✅ Dashboard web : répond sur le port 9119 (${host})"
        ok=1
        break
      fi
    done
    if [ "$ok" -eq 0 ]; then
      log "❌ Dashboard web : ne répond pas sur le port 9119"
      alerte_discord "Le dashboard Hermes (port 9119) ne répond pas"
    fi
  else
    log "⚠️  curl non installé"
  fi
}

check_tailscale() {
  if command -v tailscale >/dev/null 2>&1; then
    if tailscale status >/dev/null 2>&1; then
      log "✅ Tailscale : opérationnel"
    else
      log "❌ Tailscale : non opérationnel"
      alerte_discord "Tailscale ne répond pas sur le NAS"
    fi
  else
    log "⚠️  tailscale non installé"
  fi
}

{
  log "=== Début de la vérification ==="
  check_pm2
  check_docker
  check_hermes
  check_dashboard
  check_tailscale
  log "=== Fin de la vérification ==="
  echo ""
} >> "$LOG" 2>&1
