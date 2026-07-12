#!/usr/bin/env bash
# Auto-decrypt a syncthing'd (or otherwise synced) WhatsApp backup into the zkm inbox
# `source_db`, then run `zkm convert whatsapp` so transcripts stay current.
#
# Meant to be triggered by zkm-whatsapp-decrypt.path (systemd --user) whenever the
# backup folder changes; idempotent via the newer-than guard, so repeated triggers
# (or a backstop timer) are cheap no-ops.
#
# Configure via environment variables (defaults below are examples — edit to taste).
# The backup key is read from the OS keyring (libsecret) — never stored on disk —
# the same way tools like mbsync's PassCmd do. Store it once:
#   secret-tool store --label="whatsapp backup key" service zkm/whatsapp account backup
#
# wa_decrypt_pilot.py needs `wa-crypt-tools`, which is deliberately NOT a zkm-whatsapp
# dependency (decryption is out of convert() scope); it is provided ephemerally via
# `uv run --with`.
set -euo pipefail

CRYPT15="${WA_CRYPT15:-$HOME/Sync/WhatsApp/Databases/msgstore.db.crypt15}"  # synced backup
OUT="${WA_OUT:-$HOME/knowledge/inbox/whatsapp/msgstore.db}"                 # = zkm whatsapp.source_db
KEYREF="${WA_KEYREF:-keyring:zkm/whatsapp:backup}"                          # keyring:<service>:<account>
REPO="${WA_REPO:-$HOME/src/zkm-whatsapp}"                                   # this plugin's checkout
STORE="${WA_STORE:-$HOME/knowledge}"                                       # zkm store root
ZKM="${ZKM_BIN:-zkm}"  # systemd --user has a minimal PATH; set an absolute path if needed
LOCK="${WA_LOCK:-${OUT%/*}/.wa-decrypt.lock}"

# Sync-gate config: the .path watcher fires many times/minute during the daily sync
# burst (each fire is a cheap no-op via the guards below), but we still don't want to
# decrypt a half-synced snapshot mid-burst. Poll the sync tool's REST completion API
# until it reports the folder fully synced, so we decrypt the newest backup exactly
# once per sync cycle instead of thrashing. Written against Syncthing's REST API;
# adapt WA_SYNC_* / wait_for_sync() if you use a different sync tool.
SYNC_FOLDER="${WA_SYNC_FOLDER:-whatsapp}"        # syncthing folder id (not label)
SYNC_URL="${WA_SYNC_URL:-http://127.0.0.1:8384}" # syncthing GUI/REST address
SYNC_TIMEOUT="${WA_SYNC_TIMEOUT:-900}"           # bounded wait, seconds (15 min)
SYNC_POLL="${WA_SYNC_POLL:-5}"                   # poll interval, seconds
SYNC_CONFIG="${WA_SYNC_CONFIG:-}"                # override: path to syncthing config.xml

mkdir -p "$(dirname "$OUT")"
exec 9>"$LOCK"
flock -n 9 || { echo "zkm-whatsapp-decrypt: already running, skipping"; exit 0; }

# Wait for the sync tool to report the watched folder fully synced before decrypting,
# so we act on the newest complete backup rather than a mid-sync partial write. The
# API key is read at runtime from the sync tool's own config file — never copied or
# hardcoded. If the API is unreachable or misconfigured, log loudly and proceed
# anyway (the wrapper's own newer-than guard above still protects against acting on
# a stale/partial file); only a genuine "still syncing past the deadline" times out
# with a nonzero exit, since that's the one case that must not fail silently.
wait_for_sync() {
  local cfg="$SYNC_CONFIG"
  if [[ -z "$cfg" ]]; then
    for c in "$HOME/.local/state/syncthing/config.xml" "$HOME/.config/syncthing/config.xml"; do
      [[ -f "$c" ]] && { cfg="$c"; break; }
    done
  fi
  if [[ -z "$cfg" || ! -f "$cfg" ]]; then
    logger -t zkm-whatsapp-decrypt -s "sync-gate: syncthing config not found; proceeding without gate" 2>&1
    return 0
  fi

  local apikey
  apikey="$(grep -oP '(?<=<apikey>)[^<]+' "$cfg" 2>/dev/null || true)"
  if [[ -z "$apikey" ]]; then
    logger -t zkm-whatsapp-decrypt -s "sync-gate: no API key found in $cfg; proceeding without gate" 2>&1
    return 0
  fi

  local elapsed=0 resp completion needbytes
  while :; do
    if ! resp="$(curl -fsS --max-time 5 -H "X-API-Key: $apikey" \
        "$SYNC_URL/rest/db/completion?folder=$SYNC_FOLDER" 2>/dev/null)"; then
      logger -t zkm-whatsapp-decrypt -s "sync-gate: syncthing REST API unreachable at $SYNC_URL (syncthing not running?); proceeding without gate" 2>&1
      return 0
    fi

    completion="$(jq -r '.completion // empty' <<<"$resp" 2>/dev/null)"
    needbytes="$(jq -r '.needBytes // empty' <<<"$resp" 2>/dev/null)"
    if [[ -z "$completion" ]]; then
      logger -t zkm-whatsapp-decrypt -s "sync-gate: unexpected syncthing response for folder '$SYNC_FOLDER' ($resp); proceeding without gate" 2>&1
      return 0
    fi

    if [[ "$needbytes" == "0" ]] || awk "BEGIN{exit !($completion >= 100)}"; then
      [[ "$elapsed" -gt 0 ]] && echo "zkm-whatsapp-decrypt: sync-gate: folder '$SYNC_FOLDER' fully synced after ${elapsed}s wait"
      return 0
    fi

    if [[ "$elapsed" -ge "$SYNC_TIMEOUT" ]]; then
      logger -t zkm-whatsapp-decrypt -s "sync-gate: TIMEOUT after ${SYNC_TIMEOUT}s waiting for syncthing folder '$SYNC_FOLDER' to finish syncing (last completion=${completion}%, needBytes=${needbytes})"
      exit 1
    fi

    sleep "$SYNC_POLL"
    elapsed=$((elapsed + SYNC_POLL))
  done
}

wait_for_sync

[[ -f "$CRYPT15" ]] || { echo "zkm-whatsapp-decrypt: no backup at $CRYPT15"; exit 0; }

# Idempotent: skip the pipeline when the decrypted db is already at least as new as the
# backup (so triggers for unrelated files in the folder are cheap no-ops).
if [[ -f "$OUT" && "$OUT" -nt "$CRYPT15" ]]; then
  echo "zkm-whatsapp-decrypt: $OUT already current; skipping"
  exit 0
fi

# Decrypt to a temp file, then atomic rename so `zkm convert` never sees a half-written db.
TMP="$(mktemp "${OUT}.XXXXXX")"
trap 'rm -f "$TMP"' EXIT
cd "$REPO"
uv run --with wa-crypt-tools python scripts/wa_decrypt_pilot.py \
    --key-source "$KEYREF" "$CRYPT15" "$TMP"
mv -f "$TMP" "$OUT"
trap - EXIT
echo "zkm-whatsapp-decrypt: wrote $OUT from $(basename "$CRYPT15")"

# Keep the knowledge base current. --no-amenders so an unattended run never blocks on a
# local amender/expand model; run a full `zkm convert whatsapp` by hand for amendments.
cd "$STORE"
"$ZKM" convert whatsapp --no-amenders
echo "zkm-whatsapp-decrypt: zkm convert whatsapp done"
