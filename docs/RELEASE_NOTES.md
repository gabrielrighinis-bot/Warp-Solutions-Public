# WARP (I Am Speed) - Release Notes

## WARP 1.0.0 (2026-05-05)

### Initial Release âœ¨

#### Features
- **Auto-update System**: Checks for new versions on startup and auto-installs silently
- **Analytics Tracking**: Logs app usage, errors, and update events locally
- **Cross-platform Support**: Windows + macOS native applications
- **Professional Installer**: NSIS for Windows, DMG for macOS with shortcuts and registry entries
- **Offline Mode**: Graceful degradation if update server unreachable
- **Configuration Management**: Centralized config.json for server IP, update URL, and features

#### Improvements
- Full project reorganization into logical module structure (src/backend, src/frontend, src/core)
- Proper Python package layout with setup and configuration utilities
- Comprehensive build pipeline for multi-platform distribution

#### Bug Fixes
- Fixed CORS configuration for restricted local access
- Corrected serveur.py path resolution for new directory structure
- Fixed batch scripts for launcher relocation

#### Known Issues
- Kdrive URL must be configured in config.json before first run
- macOS Gatekeeper may show security warning on first launch (normal behavior)
- Update checks require internet connectivity (app continues offline)

#### System Requirements
- **Windows**: Windows 10+ (64-bit)
- **macOS**: macOS 10.14+ (Intel or Apple Silicon)
- **Python**: 3.10+ (for development)
- **Network**: Optional; updates require internet

#### Installation
- Windows: Download `WARP-setup-1.0.0.exe` and run installer
- macOS: Download `WARP-1.0.0.dmg`, mount and drag app to Applications

#### Download
Installers available from Kdrive releases folder (configure `kdrive_releases_url` in config.json).

---

## Migration from Previous Versions

This is the initial v1.0.0 release. No migration needed.

---

## Contributors

- Jesus (Substi.ai)

---

## Changelog Archive

Previous development history available in `docs/reports/CHANGELOG.md`.

