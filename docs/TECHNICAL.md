# WARP Technical Architecture

## Overview

WARP (I Am Speed) is a cross-platform desktop application (Windows + macOS) with integrated auto-update and analytics.

**Architecture**: Client-Server (local)
- **Client**: CustomTkinter GUI (`src/frontend/interface.py`)
- **Server**: Flask REST API (`src/backend/serveur.py`)
- **Core**: Update + Analytics modules (`src/core/`)

---

## System Architecture

```
â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”
â”‚                    End User Machine                         â”‚
â”œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”¤
â”‚                                                             â”‚
â”‚  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”         â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”  â”‚
â”‚  â”‚  WARP GUI Client    â”‚â—„â”€HTTPâ”€â”€â–ºâ”‚  Flask REST Server   â”‚  â”‚
â”‚  â”‚  (CustomTkinter)   â”‚ :5000   â”‚  (localhost:5000)    â”‚  â”‚
â”‚  â”‚  - Check updates   â”‚         â”‚  - /api/config       â”‚  â”‚
â”‚  â”‚  - Analytics log   â”‚         â”‚  - /api/analytics    â”‚  â”‚
â”‚  â”‚  - User input      â”‚         â”‚  - /health           â”‚  â”‚
â”‚  â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜         â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜  â”‚
â”‚         â–²                                                   â”‚
â”‚         â”‚                                                   â”‚
â”‚         â”‚ On startup:                                       â”‚
â”‚         â”‚ 1. Check updates from Kdrive                      â”‚
â”‚         â”‚ 2. Log app_start event                            â”‚
â”‚         â”‚                                                   â”‚
â”‚  â”Œâ”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”  â”‚
â”‚  â”‚          Local Storage (%APPDATA%/WARP)               â”‚  â”‚
â”‚  â”‚  â”œâ”€ analytics.log (JSON lines)                       â”‚  â”‚
â”‚  â”‚  â”œâ”€ update.log (timestamped)                         â”‚  â”‚
â”‚  â”‚  â””â”€ .user_id (anonymous device hash)                â”‚  â”‚
â”‚  â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜  â”‚
â”‚                                                             â”‚
â””â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”˜
                          â–²
                          â”‚ On update available:
                          â”‚ 1. Download .exe/.dmg
                          â”‚ 2. Verify checksum
                          â”‚ 3. Run installer
                          â”‚ 4. Restart app
                          â”‚
                    Kdrive Releases
                    (versions.json)
```

---

## Module Structure

```
src/
â”œâ”€â”€ backend/
â”‚   â””â”€â”€ serveur.py          # Flask API server
â”œâ”€â”€ frontend/
â”‚   â””â”€â”€ interface.py        # CustomTkinter GUI (main entry point)
â””â”€â”€ core/
    â”œâ”€â”€ updater.py          # Auto-update logic
    â””â”€â”€ analytics.py        # Usage tracking + logging
```

### backend/serveur.py
- **Port**: 0.0.0.0:5000 (all interfaces)
- **Key Endpoints**:
  - `GET /api/config` â†’ version, server_ip, server_name
  - `POST /api/analytics` â†’ receive analytics events
  - `GET /health` â†’ server status
- **Logging**: `{APP_DATA}/WARP/server.log`

### frontend/interface.py
- **Framework**: CustomTkinter (tkinter fork with dark mode support)
- **On Startup**:
  1. Create UI
  2. Check server health
  3. **Background thread**: Check for updates
  4. Log analytics `app_start` event
- **On Close**:
  - Log analytics `app_close` event with session duration
- **Update Integration**:
  - Calls `updater.check_for_updates()` in background
  - Displays notification if new version available
  - Optional auto-install (commented out by default)

### core/updater.py
- **Class**: `WARPUpdater`
- **Key Methods**:
  - `check_for_updates()` â†’ (bool update_available, str new_version)
  - `download_update(version)` â†’ str installer_path
  - `install_update(installer_path)` â†’ bool success
  - `run_auto_update()` â†’ full workflow
- **Config Sources** (priority):
  1. `config/config.json` (local)
  2. `%APPDATA%/WARP/config.json` (installed)
  3. `~/Library/Application Support/WARP/config.json` (macOS)
- **Version Format**: SemVer (1.0.0)
- **Logging**: `{APP_DATA}/WARP/update.log`

### core/analytics.py
- **Class**: `Analytics`
- **Events Tracked**:
  - `app_start` â†’ version, os, platform
  - `app_close` â†’ session_duration_seconds
  - `update_available` â†’ old_version, new_version, accepted
  - `update_started` â†’ version
  - `update_completed` â†’ version, success, error
  - `feature_used` â†’ feature_name, metadata
  - `error` â†’ error_type, message, version
  - `generation` â†’ model, input_length, output_length, duration_seconds, success
  - `performance` â†’ operation, duration_ms
- **Storage**: JSON lines format, local file
  ```json
  {"timestamp": "2026-05-06T10:30:15Z", "session_id": "abc123", "user_id": "xyz789", "event": "app_start", "version": "1.0.0", "os": "Windows"}
  ```
- **User ID**: Anonymous hash of hostname (persistent across sessions)
- **Session ID**: 8-char random per session

---

## Configuration (config.json)

Located in: `config/config.json` (embedded in executable)

```json
{
  "app_name": "WARP",
  "app_version": "1.0.0",
  "display_name": "WARP - I Am Speed",
  "description": "IA-powered task automation",
  "server_ip": "127.0.0.1",
  "server_port": 5000,
  "kdrive_releases_url": "https://kdrive.example.com/WARP-releases",
  "check_update_interval_seconds": 3600,
  "auto_update_enabled": true,
  "log_analytics": true,
  "author": "Jesus",
  "organization": "Substi.ai",
  "release_date": "2026-05-05",
  "github_repo": "https://github.com/your-org/WARP",
  "support_email": "support@substi.ai"
}
```

**Key Fields**:
- `app_version`: Current version (SemVer)
- `kdrive_releases_url`: Base URL where `versions.json` is hosted
- `check_update_interval_seconds`: How often to check for updates (in seconds)
- `auto_update_enabled`: Enable/disable automatic updates

---

## Build Pipeline

### build-windows.py
1. Read version from `config/config.json`
2. PyInstaller compile `interface.py` â†’ `dist/WARP.exe`
3. Include `config/config.json`, `templates/template.html` in exe
4. Generate NSI script from template
5. NSIS compile â†’ `dist/WARP-setup-{VERSION}.exe` (installer)
6. Create `manifest.json` with checksums

### build-macos.py
Similar to Windows but:
1. PyInstaller creates `.app` bundle
2. create-dmg creates `.dmg` image
3. Output: `dist/WARP-{VERSION}.dmg`

### build-all.py
Orchestrator:
1. Validate required files (config, interface, icons)
2. Clean old builds
3. Run platform-specific builders
4. Generate SHA256 checksums
5. Create global `manifest.json`
6. Create `versions.json` template for Kdrive

---

## Update Flow (Detailed)

```
App Startup
    â†“
    â”œâ”€ MainThread: Setup UI
    â”‚
    â”œâ”€ BackgroundThread: Check Updates
    â”‚    â”œâ”€ GET https://kdrive.../versions.json
    â”‚    â”œâ”€ Parse remote_version
    â”‚    â”œâ”€ Compare with local_version
    â”‚    â”‚
    â”‚    â”œâ”€ IF remote > local:
    â”‚    â”‚    â”œâ”€ Log update_available event
    â”‚    â”‚    â”œâ”€ Display notification
    â”‚    â”‚    â”‚
    â”‚    â”‚    â”œâ”€ IF auto_update_enabled:
    â”‚    â”‚    â”‚    â”œâ”€ Download installer (.exe/.dmg)
    â”‚    â”‚    â”‚    â”œâ”€ Verify SHA256 checksum
    â”‚    â”‚    â”‚    â”‚    â”œâ”€ IF valid:
    â”‚    â”‚    â”‚    â”‚    â”‚    â”œâ”€ Log update_started
    â”‚    â”‚    â”‚    â”‚    â”‚    â”œâ”€ Run installer (silent)
    â”‚    â”‚    â”‚    â”‚    â”‚    â”œâ”€ Wait for completion
    â”‚    â”‚    â”‚    â”‚    â”‚    â”œâ”€ Log update_completed (success=true)
    â”‚    â”‚    â”‚    â”‚    â”‚    â”œâ”€ Restart app
    â”‚    â”‚    â”‚    â”‚    â”‚
    â”‚    â”‚    â”‚    â”‚    â””â”€ ELSE (invalid):
    â”‚    â”‚    â”‚    â”‚         â”œâ”€ Log error (checksum mismatch)
    â”‚    â”‚    â”‚    â”‚         â””â”€ Continue with current version
    â”‚    â”‚    â”‚    â”‚
    â”‚    â”‚    â”‚    â””â”€ IF download fails:
    â”‚    â”‚    â”‚         â”œâ”€ Log error (network/404)
    â”‚    â”‚    â”‚         â””â”€ Continue with current version
    â”‚    â”‚    â”‚
    â”‚    â”‚    â””â”€ ELSE (manual):
    â”‚    â”‚         â””â”€ Show "Update available" button/menu
    â”‚    â”‚
    â”‚    â””â”€ IF network error or offline:
    â”‚         â””â”€ Continue with current version (graceful)
    â”‚
    â””â”€ Log app_start event
```

---

## Logging & Persistence

### Storage Locations

**Windows**:
- Logs: `%APPDATA%\WARP\` (typically `C:\Users\{user}\AppData\Local\WARP\`)
- Files: `analytics.log`, `update.log`, `.user_id`

**macOS**:
- Logs: `~/Library/Application Support/WARP/`
- Files: `analytics.log`, `update.log`, `.user_id`

### Log Rotation (Optional, Future)
Currently no rotation. Recommended to implement:
- Archive logs > 30 days
- Compress old logs
- Delete logs > 90 days

---

## Security Considerations

1. **Checksums**: Every downloaded installer verified with SHA256 before install
2. **HTTPS**: All Kdrive URLs should use HTTPS (not HTTP) in production
3. **Code Signing**:
   - Windows: Optionally sign .exe with certificate
   - macOS: Should sign .app with Apple Developer certificate (avoids Gatekeeper warnings)
4. **User Privacy**: Analytics only track local events; no data sent to cloud unless user opts in
5. **Config Protection**: `config.json` embedded in exe; not modifiable by end user (by design)

---

## Performance Notes

- **Update Check**: ~1-2 seconds (network + JSON parse)
- **Download**: Depends on bandwidth (typically 30-90 MB .exe, 50-150 MB .dmg)
- **Install**: ~5-30 seconds depending on disk speed
- **Analytics Write**: <1ms per event (async file write)

---

## Error Handling

| Scenario | Behavior |
|----------|----------|
| Update check timeout | Log warning, continue with current version |
| Kdrive URL unreachable | Retry next session; app continues normally |
| Download fails (404) | Log error, show notification, continue current |
| Checksum mismatch | Log error, refuse install, continue current |
| Installer corrupted | OS error handling; log, continue current |
| Offline mode | Skip update check, app works normally |

---

## Testing

See `tests/` folder for automated tests:
- `test_updater.py` â†’ Version comparison, download, install
- `test_analytics.py` â†’ Event logging, storage
- `test_config.py` â†’ Config loading, fallback paths

Run tests:
```bash
pytest tests/ -v
```

---

## Future Enhancements

1. **Staged Rollout**: Deploy v1.0.1 to 10% users first, then 50%, then 100%
2. **Analytics Dashboard**: Web interface to view usage stats
3. **Differential Updates**: Download only changed files (reduces .exe size)
4. **Signature Verification**: Cryptographic verification of installers
5. **Rollback Mechanism**: Keep previous version, allow rollback if issues
6. **Beta Channel**: Separate `versions-beta.json` for pre-release testing

---

## Contributing

For development setup, see `scripts/dev/setup_check.py`.

For build troubleshooting, see `docs/DEPLOYMENT.md`.

