# Antigravity Chat & SQLite Conversation Recovery Guide

A safe, **zero-data-loss** playbook for recovering corrupted **Google Antigravity** conversation databases (`*.db`) — such as `database disk image is malformed`, infinite loading spinners, or RPC 500 errors after a crash or forced process kill (`Stop-Process -Force`).

> **Zero secrets or personal data are included here.** Always work on a **copy** of your database first and never delete the original until the recovered DB is verified.

---

## Common Causes
1. **Abrupt process termination** (e.g., force-killing Antigravity or `language_server` during an active SQLite write).
2. **Torn WAL / B-Tree overflow page damage** inside `<conversation-id>.db` (`database disk image is malformed`).
3. **Oversized chats (300+ / 10,000+ steps)** causing compaction failures, UI timeouts (`ERR_TIMED_OUT`), or API `HTTP 400` / `HTTP 502` errors.

---

## Step-by-Step Recovery Playbook

### Step 1: Close Antigravity Completely
Do **not** touch live `.db`, `.db-wal`, or `.db-shm` files while Antigravity or `language_server` is still running.

### Step 2: Take a Byte-for-Byte Cold Backup (+ SHA-256)
Copy the corrupted `.db` (plus any `.db-wal` / `.db-shm` files) into a separate backup folder before doing anything:

```powershell
$id = "<conversation-id>"
$src = "$env:USERPROFILE\.gemini\antigravity\conversations"
$bak = "$env:USERPROFILE\.gemini\antigravity\recovery_backup_$(Get-Date -Format 'yyyyMMdd_HHmmss')"
New-Item -ItemType Directory -Path $bak -Force | Out-Null
Copy-Item "$src\$id.db*" -Destination $bak -Force
Get-FileHash "$bak\$id.db" -Algorithm SHA256
```

### Step 3: Check Database Integrity (Read-Only)
```python
import sqlite3

con = sqlite3.connect(r"path\to\backup\<conversation-id>.db")
print("quick_check:", con.execute("PRAGMA quick_check").fetchall())
print("integrity_check:", con.execute("PRAGMA integrity_check").fetchall())
con.close()
```

### Step 4: Offline Salvage with Streaming `fetchmany()` (Do NOT use `iterdump()` alone)
> **Important lesson:** Python's `con.iterdump()` stops at the **first** corrupt row and throws an exception, making later healthy rows look "lost". Use row-by-row / chunked `fetchmany()` and skip only unreadable pages/rowids into a brand-new SQLite database.

1. Copy the exact table DDL (`trajectory_meta`, `steps`, `gen_metadata`, `executor_metadata`, `parent_references`, `trajectory_metadata_blob`, `battle_mode_infos`) into a fresh `<id>.salvaged.db`.
2. Read healthy rows from each table using `fetchmany()` (falling back to individual `rowid` range scans around corrupt B-tree pages).
3. Verify zero duplicate primary keys and preserve `trajectory_meta` intact.

### Step 5: Verify the Salvaged Database
Before swapping anything live, confirm:
- `PRAGMA quick_check` returns `[('ok',)]`
- `PRAGMA integrity_check` returns `[('ok',)]`
- Expected `steps` row count and `trajectory_meta` IDs match the original
- Check `transcript.jsonl` (if present under `<appDataDir>\brain\<conversation-id>\.system_generated\logs\transcript.jsonl`) to compare missing step indices

### Step 6: Atomic Swap (Keep the Original Backup!)
1. Rename the damaged live file to `<id>.db.corrupted_original`.
2. Move `<id>.salvaged.db` into place as `<id>.db`.
3. Reopen Antigravity and verify the conversation loads cleanly.
4. Keep the cold backup until you are 100% sure everything is healthy.

---

## Important Limit: `transcript.jsonl` Cannot Be Directly Re-Imported into SQLite
Even when `transcript.jsonl` still has 100% of the conversation text, **do not fabricate synthetic rows into `steps`**.  
Antigravity's `step_payload` column uses proprietary binary **Protocol Buffers (Protobuf)** with internal tags and timestamps. Synthesizing fake binary payloads risks crashing deserialization.

**What to do instead:**
- Export any missing step ranges from `transcript.jsonl` into a readable **Markdown / JSONL appendix** (e.g. `RECOVERED_TRANSCRIPT_APPENDIX.md`).
- Start a **new short conversation** and feed it a concise **state handoff `.md` summary** rather than trying to reload a massive or damaged chat history in the UI.

---

## Prevention Checklist
- Never run `Stop-Process -Force` on `Antigravity` or `language_server` while a turn is actively writing.
- Keep chats focused — start **`+ New Conversation`** when a thread gets very long (especially with free cloud models or local Ollama).
- Periodically keep a cold backup of important project notes in Markdown (`*.md`) outside the conversation SQLite DB.
- Keep `*.db`, `*.db-wal`, `*.db-shm`, and recovery backups **excluded from Git** and cloud auto-sync folders that create conflict duplicates.
