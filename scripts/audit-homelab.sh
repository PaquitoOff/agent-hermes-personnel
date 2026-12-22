#!/usr/bin/env bash
# audit-homelab.sh — inventaire matériel et logiciel, LECTURE SEULE (ne modifie rien)
# Fonctionne sur Void, Debian, Ubuntu, Arch, et depuis une clé live USB.
# Usage : sudo bash audit-homelab.sh
#   (sans sudo, les sections RAM détaillée, SMART et modèle de machine seront vides)
# Résultat : un fichier audit-<machine>-<date>.txt dans le dossier courant.

HOST="$(hostname 2>/dev/null || cat /etc/hostname 2>/dev/null || echo machine)"
OUT="audit-${HOST}-$(date +%Y%m%d).txt"

sec() { printf '\n===== %s =====\n' "$1"; }
has() { command -v "$1" >/dev/null 2>&1; }
run() { if has "$1"; then "$@" 2>&1; else echo "[absent] $1"; fi; }
asuser() { # exécute en tant qu'utilisateur normal (pm2, docker rootless…)
  if [ -n "$SUDO_USER" ]; then sudo -u "$SUDO_USER" -H "$@" 2>&1; else "$@" 2>&1; fi
}

anonymize() { # remplace les données sensibles par des placeholders génériques
  local src="$1"
  local dst="${src%.txt}-anon.txt"
  local user="${SUDO_USER:-$(whoami 2>/dev/null || echo user)}"
  sed \
    -e "s/$HOST/machine/g" \
    -e "s/$user/user/g" \
    -e 's/\b\(127\.0\.0\.1\|0\.0\.0\.0\|255\.255\.255\.255\)\b/&/g' \
    -e 's/[0-9]\{1,3\}\.[0-9]\{1,3\}\.[0-9]\{1,3\}\.[0-9]\{1,3\}/IP.X.X.X/g' \
    -e 's/[0-9a-fA-F]\{2\}:[0-9a-fA-F]\{2\}:[0-9a-fA-F]\{2\}:[0-9a-fA-F]\{2\}:[0-9a-fA-F]\{2\}:[0-9a-fA-F]\{2\}/AA:BB:CC:DD:EE:FF/g' \
    -e "s|/home/[^ /]*|/home/user|g" \
    "$src" > "$dst" 2>/dev/null || true
  echo "Rapport anonymisé : $(pwd)/$dst"
}

{
sec "SYSTEME"
date
uname -a
grep -E '^(PRETTY_NAME|ID|VERSION_ID)=' /etc/os-release 2>/dev/null
echo "init (PID 1) : $(ps -p 1 -o comm= 2>/dev/null)"
echo "CPU 64 bits : $(grep -qw lm /proc/cpuinfo && echo oui || echo NON)"
uptime

sec "MACHINE (modèle exact, nécessite root)"
for k in system-manufacturer system-product-name system-version bios-version bios-release-date; do
  printf '%-22s ' "$k"; run dmidecode -s "$k"
done

sec "CPU"
run lscpu | grep -E 'Architecture|Model name|^CPU\(s\)|Thread\(s\)|Core\(s\)|max MHz|Virtualization'

sec "RAM"
free -h
echo "--- capacité max et nombre de slots"
run dmidecode -t 16 | grep -E 'Maximum Capacity|Number Of Devices'
echo "--- barrettes (Form Factor 'Row Of Chips' = RAM soudée)"
run dmidecode -t 17 | grep -E '^\s+(Size|Form Factor|Locator|Type|Speed|Part Number):'

sec "STOCKAGE"
run lsblk -d -o NAME,SIZE,TYPE,ROTA,TRAN,MODEL
run lsblk -o NAME,SIZE,FSTYPE,MOUNTPOINT
df -hT -x tmpfs -x devtmpfs 2>/dev/null
echo "--- usure eMMC (si présente)"
for f in /sys/block/mmcblk*/device/life_time /sys/block/mmcblk*/device/pre_eol_info; do
  [ -r "$f" ] && echo "$f : $(cat "$f")"
done
echo "--- SMART"
if has smartctl; then
  for d in $(lsblk -dn -o NAME,TYPE | awk '$2=="disk"{print $1}'); do
    echo "--- /dev/$d"
    smartctl -H -A "/dev/$d" 2>&1 | grep -E 'overall-health|Power_On_Hours|Reallocated_Sector|Wear_Leveling|Percentage Used|Media_Wearout|Available Spare:'
  done
else
  echo "[absent] smartctl (paquet smartmontools)"
fi

sec "GPU / AFFICHAGE"
if has lspci; then lspci -nn | grep -iE 'vga|3d|display'; else echo "[absent] lspci (paquet pciutils)"; fi
if has nvidia-smi; then
  nvidia-smi --query-gpu=name,memory.total,driver_version,power.limit --format=csv
fi

sec "RESEAU"
run ip -br link
run ip -br addr
ip route 2>/dev/null | head -5
echo "--- interfaces : vitesse / sans-fil"
for i in /sys/class/net/*; do
  n=$(basename "$i"); [ "$n" = lo ] && continue
  echo "$n  vitesse=$(cat "$i/speed" 2>/dev/null || echo '?') Mb/s  wifi=$([ -d "$i/wireless" ] && echo oui || echo non)"
done
if has lspci; then echo "--- cartes réseau PCI"; lspci | grep -iE 'ethernet|network'; fi
if has lsusb; then echo "--- adaptateurs USB réseau"; lsusb | grep -iE 'ethernet|network|wlan|wireless|realtek|asix'; fi

sec "BATTERIE"
for b in /sys/class/power_supply/BAT*; do
  [ -d "$b" ] || continue
  echo "$b : statut=$(cat "$b/status" 2>/dev/null) charge=$(cat "$b/capacity" 2>/dev/null)% cycles=$(cat "$b/cycle_count" 2>/dev/null)"
  for p in energy charge; do
    [ -r "$b/${p}_full" ] && echo "  capacité actuelle/origine : $(cat "$b/${p}_full") / $(cat "$b/${p}_full_design")"
  done
done

sec "TEMPERATURES"
run sensors

sec "PROCESSUS LES PLUS GOURMANDS EN RAM"
ps aux --sort=-%mem 2>/dev/null | head -12

sec "PORTS EN ECOUTE (ce qui est exposé)"
run ss -tulpn

sec "OUTILS INSTALLES"
for c in docker podman node npm pnpm pm2 python3 git tailscale ollama hermes; do
  printf '%-9s ' "$c"
  if has "$c"; then "$c" --version 2>/dev/null | head -1; else echo absent; fi
done
echo "--- pm2"
has pm2 && asuser pm2 ls
echo "--- docker"
has docker && run docker ps --format '{{.Names}}\t{{.Image}}\t{{.Status}}'
echo "--- tailscale"
has tailscale && tailscale status 2>&1 | head -15
} > "$OUT" 2>&1

if [ -n "$SUDO_USER" ]; then chown "$SUDO_USER" "$OUT"; fi
echo "Rapport écrit : $(pwd)/$OUT"
anonymize "$OUT"
