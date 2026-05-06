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
┌─────────────────────────────────────────────────────────────┐
│                    End User Machine                         │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌────────────────────┐         ┌──────────────────────┐  │
│  │  WARP GUI Client    │◄─HTTP──►│  Flask REST Server   │  │
│  │  (CustomTkinter)   │ :5000   │  (localhost:5000)    │  │
│  │  - Check updates   │         │  - /api/config       │  │
│  │  - Analytics log   │         │  - /api/analytics    │  │
│  │  - User input      │         │  - /health           │  │
│  └────────────────────┘         └──────────────────────┘  │
│         ▲                                                   │
│         │                                                   │
│         │ On startup:                                       │
│         │ 1. Check updates from Kdrive                      │
│         │ 2. Log app_start event                            │
│         │                                                   │
│  ┌──────────────────────────────────────────────────────┐  │
│  │          Local Storage (%APPDATA%/WARP)               │  │
│  │  ├─ analytics.log (JSON lines)                       │  │
│  │  ├─ update.log (timestamped)                         │  │
│  │  └─ .user_id (anonymous device hash)                │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                             │
└─────────────────────────────────────────────────────────────┘
                          â–²
                          │ On update available:
                          │ 1. Download .exe/.dmg
                          │ 2. Verify checksum
                          │ 3. Run installer
                          │ 4. Restart app
                          │
                    Kdrive Releases
                    (versions.json)
```

---

## Module Structure

```
src/
├── backend/
│   └── serveur.py          # Flask API server
├── frontend/
│   └── interface.py        # CustomTkinter GUI (main entry point)
└── core/
    ├── updater.py          # Auto-update logic
    └── analytics.py        # Usage tracking + logging
```

### backend/serveur.py
- **Port**: 0.0.0.0:5000 (all interfaces)
- **Key Endpoints**:
  - `GET /api/config` → version, server_ip, server_name
  - `POST /api/analytics` → receive analytics events
  - `GET /health` → server status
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
  - `check_for_updates()` → (bool update_available, str new_version)
  - `download_update(version)` → str installer_path
  - `install_update(installer_path)` → bool success
  - `run_auto_update()` → full workflow
- **Config Sources** (priority):
  1. `config/config.json` (local)
  2. `%APPDATA%/WARP/config.json` (installed)
  3. `~/Library/Application Support/WARP/config.json` (macOS)
- **Version Format**: SemVer (1.0.0)
- **Logging**: `{APP_DATA}/WARP/update.log`

### core/analytics.py
- **Class**: `Analytics`
- **Events Tracked**:
  - `app_start` → version, os, platform
  - `app_close` → session_duration_seconds
  - `update_available` → old_version, new_version, accepted
  - `update_started` → version
  - `update_completed` → version, success, error
  - `feature_used` → feature_name, metadata
  - `error` → error_type, message, version
  - `generation` → model, input_length, output_length, duration_seconds, success
  - `performance` → operation, duration_ms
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
2. PyInstaller compile `interface.py` → `dist/WARP.exe`
3. Include `config/config.json`, `templates/template.html` in exe
4. Generate NSI script from template
5. NSIS compile → `dist/WARP-setup-{VERSION}.exe` (installer)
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
    ↓
    ├─ MainThread: Setup UI
    │
    ├─ BackgroundThread: Check Updates
    │    ├─ GET https://kdrive.../versions.json
    │    ├─ Parse remote_version
    │    ├─ Compare with local_version
    │    │
    │    ├─ IF remote > local:
    │    │    ├─ Log update_available event
    │    │    ├─ Display notification
    │    │    │
    │    │    ├─ IF auto_update_enabled:
    │    │    │    ├─ Download installer (.exe/.dmg)
    │    │    │    ├─ Verify SHA256 checksum
    │    │    │    │    ├─ IF valid:
    │    │    │    │    │    ├─ Log update_started
    │    │    │    │    │    ├─ Run installer (silent)
    │    │    │    │    │    ├─ Wait for completion
    │    │    │    │    │    ├─ Log update_completed (success=true)
    │    │    │    │    │    ├─ Restart app
    │    │    │    │    │
    │    │    │    │    └─ ELSE (invalid):
    │    │    │    │         ├─ Log error (checksum mismatch)
    │    │    │    │         └─ Continue with current version
    │    │    │    │
    │    │    │    └─ IF download fails:
    │    │    │         ├─ Log error (network/404)
    │    │    │         └─ Continue with current version
    │    │    │
    │    │    └─ ELSE (manual):
    │    │         └─ Show "Update available" button/menu
    │    │
    │    └─ IF network error or offline:
    │         └─ Continue with current version (graceful)
    │
    └─ Log app_start event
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
- `test_updater.py` → Version comparison, download, install
- `test_analytics.py` → Event logging, storage
- `test_config.py` → Config loading, fallback paths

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

