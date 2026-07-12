# Auto-decrypt + convert (systemd --user example)

Event-driven automation: when your synced WhatsApp backup folder changes, decrypt the
latest `msgstore.db.crypt15` into the zkm inbox `source_db` and run `zkm convert whatsapp`,
so transcripts stay current with no manual step.

Pieces:

| File | Role |
|---|---|
| `zkm-whatsapp-decrypt.sh` | Wrapper: decrypt (via `scripts/wa_decrypt_pilot.py`) → atomic-rename into `source_db` → `zkm convert whatsapp`. Idempotent (newer-than guard), `flock`'d. Configurable via `WA_*` env. |
| `zkm-whatsapp-decrypt.service` | `oneshot` that runs the wrapper. |
| `zkm-whatsapp-decrypt.path` | Watches the backup folder (`PathModified`) and triggers the service on change. |

## Setup

1. **Store the backup key in the OS keyring** (libsecret — never on disk), same scheme as
   e.g. mbsync's `PassCmd`:
   ```bash
   secret-tool store --label="whatsapp backup key" service zkm/whatsapp account backup
   ```
   The wrapper resolves it via `--key-source keyring:zkm/whatsapp:backup`.

2. **Install the wrapper** and make it executable:
   ```bash
   install -m755 zkm-whatsapp-decrypt.sh ~/.local/bin/zkm-whatsapp-decrypt.sh
   ```
   Edit the `WA_*` defaults (backup path, `source_db`, keyring ref, store root) or set them
   as `Environment=` lines in the `.service`. **`WA_REPO` defaults to `$HOME/src/zkm-whatsapp`**
   (standalone checkout); if the plugin lives inside the zkm monorepo
   (e.g. `~/src/zkm/plugins/zkm-whatsapp`), you **must** override it:
   `Environment=WA_REPO=%h/src/zkm/plugins/zkm-whatsapp`.

3. **Install + enable the units**:
   ```bash
   cp zkm-whatsapp-decrypt.{service,path} ~/.config/systemd/user/
   systemctl --user daemon-reload
   systemctl --user enable --now zkm-whatsapp-decrypt.path
   systemctl --user start zkm-whatsapp-decrypt.service   # optional: run once now
   ```

## Notes

- **`wa-crypt-tools`** is required by `wa_decrypt_pilot.py` but is intentionally *not* a
  plugin dependency (decryption is out of `convert()` scope); the wrapper provides it
  ephemerally via `uv run --with wa-crypt-tools` (fetched + cached on first run).
- **`--no-amenders`** keeps an unattended run from blocking on a local amender/expand model.
  Run a full `zkm convert whatsapp` by hand when you want amendments inline.
- **Keyring under `systemd --user`** works when your login session exposes the Secret
  Service (the same precondition as any `--user` job using `secret-tool`).
- **`PATH`** under `systemd --user` is minimal; set `ZKM_BIN` to an absolute path (e.g.
  `~/.local/bin/zkm`) if `zkm` isn't found.
- **Start-rate limiter disabled (`StartLimitIntervalSec=0`).** A Syncthing sync delivers
  the daily backup plus several increment/tmp files in a burst, so the `.path` watcher
  fires the service many times within a second. Each fire is a cheap no-op (the wrapper's
  `flock` + newer-than guard), but systemd's default limiter (5 starts / 10s) would
  otherwise trip and fail the `.path` unit, silently stopping the watcher. The wrapper's
  own guards are the idempotency mechanism, so the limiter is disabled in the `.service`.
  (Found + fixed in the W10 live journey, 2026-06-16.)
- **Backstop:** if you prefer time-based to event-based (or as a safety net), add a
  `.timer` with `OnCalendar=daily` + `Persistent=true` pointing at the same `.service` —
  the wrapper's newer-than guard makes redundant ticks no-ops.
- **Sync-gate (avoids thrashing mid-sync):** on top of the newer-than guard, the
  wrapper now waits for Syncthing to report the watched folder **fully synced**
  (via its REST `db/completion` endpoint) before decrypting, so a burst of
  `.path` triggers during the daily sync doesn't attempt (and skip) a decrypt
  dozens of times against a partially-synced snapshot — it waits once, then
  decrypts the newest backup exactly once. Configurable via `WA_SYNC_FOLDER`
  (syncthing folder **id**, not label; default `whatsapp`), `WA_SYNC_URL`
  (default `http://127.0.0.1:8384`), `WA_SYNC_TIMEOUT` (bounded wait in
  seconds, default 900 = 15 min), `WA_SYNC_POLL` (poll interval, default 5s),
  and `WA_SYNC_CONFIG` (override the syncthing `config.xml` path the API key
  is read from; auto-detected from `~/.local/state/syncthing/` or
  `~/.config/syncthing/` otherwise). The API key is read at runtime from that
  config file and never copied elsewhere. If the REST API is unreachable
  (syncthing not running) or the config/key can't be found, this logs a
  warning (via `logger -s`, so it lands in the journal and stderr) and
  proceeds anyway — the newer-than guard still protects against acting on a
  stale file. A genuine timeout (still syncing past `WA_SYNC_TIMEOUT`) is the
  one case that fails loudly: `logger -s` + nonzero exit, never a silent skip.
