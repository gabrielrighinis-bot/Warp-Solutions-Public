# WARP Deployment Guide

## Overview

This guide walks through publishing a new version of WARP to distribution.

---

## Pre-Release Checklist

- [ ] All code committed to git
- [ ] Tests passing locally (`pytest` if available)
- [ ] Version number decided (follow SemVer: MAJOR.MINOR.PATCH)
- [ ] Kdrive releases folder prepared and accessible
- [ ] NSIS and/or create-dmg tools installed locally (for build)

---

## Release Steps

### 1. Update Version & Documentation

Update `config/config.json`:
```json
{
  "app_version": "1.0.1",
  ...
}
```

Update `docs/RELEASE_NOTES.md` with new features, fixes, known issues.

Commit:
```bash
git add config/config.json docs/RELEASE_NOTES.md
git commit -m "Release v1.0.1"
git tag v1.0.1
```

### 2. Build Installers

On **Windows** machine (or build machine with NSIS):
```bash
python build_scripts/build-windows.py
```
Output: `dist/WARP-setup-1.0.1.exe`

On **macOS** machine (or build machine with create-dmg):
```bash
python build_scripts/build-macos.py
```
Output: `dist/WARP-1.0.1.dmg`

Or combined (builds appropriate for current platform):
```bash
python build_scripts/build-all.py
```

### 3. Verify Build Artifacts

Check `dist/` folder contains:
- `WARP-setup-1.0.1.exe` (Windows)
- `WARP-1.0.1.dmg` (macOS)
- `manifest.json` (metadata + checksums)

Example manifest.json:
```json
{
  "version": "1.0.1",
  "release_date": "2026-05-06T10:30:00Z",
  "files": {
    "windows": {
      "name": "WARP-setup-1.0.1.exe",
      "size_mb": 85.5,
      "sha256": "abc123def456..."
    },
    "macos": {
      "name": "WARP-1.0.1.dmg",
      "size_mb": 120.2,
      "sha256": "xyz789abc..."
    }
  }
}
```

### 4. Publish to Kdrive (Manual or Script)

Option A: **Manual** (for testing):
1. Navigate to Kdrive releases folder
2. Upload `dist/WARP-setup-1.0.1.exe` and `dist/WARP-1.0.1.dmg`
3. Update or create `versions.json`:

```json
{
  "latest": "1.0.1",
  "releases": {
    "1.0.1": {
      "release_date": "2026-05-06T10:30:00Z",
      "changelog": "Bug fixes and improvements",
      "windows": {
        "filename": "WARP-setup-1.0.1.exe",
        "size_mb": 85.5,
        "sha256": "abc123def456..."
      },
      "macos": {
        "filename": "WARP-1.0.1.dmg",
        "size_mb": 120.2,
        "sha256": "xyz789abc..."
      }
    },
    "1.0.0": {
      ...
    }
  }
}
```

Option B: **Automated** (once `publish-release.py` implemented):
```bash
python build_scripts/publish-release.py --version 1.0.1 --kdrive-url https://kdrive.example.com/WARP
```

### 5. Update config.json Kdrive URL (if needed)

If this is first release, ensure `config/config.json` has correct `kdrive_releases_url`:
```json
{
  "kdrive_releases_url": "https://kdrive.example.com/WARP-releases",
  ...
}
```

Then rebuild if changed:
```bash
python build_scripts/build-all.py
```

### 6. Test Auto-Update Flow (Staging/Local)

1. Install current version (e.g., v1.0.0) locally
2. Update `versions.json` on Kdrive to list v1.0.1 as `latest`
3. Launch app â†’ should detect and download new version
4. Verify `%APPDATA%\WARP\update.log` (Windows) or `~/Library/Application Support/WARP/update.log` (macOS) shows download + install

### 7. Announce Release

- [ ] Post release link to team/users
- [ ] Update app homepage/wiki with new version
- [ ] Monitor logs for errors/analytics

---

## Rollback

If critical issues found:

1. Revert `versions.json` to previous version:
```json
{
  "latest": "1.0.0",
  ...
}
```

2. Users with auto-update disabled keep v1.0.1 until manual downgrade or next update check.

---

## Analytics & Monitoring

Monitor app usage/errors:
- **Windows**: `%APPDATA%\WARP\analytics.log`, `%APPDATA%\WARP\update.log`
- **macOS**: `~/Library/Application Support/WARP/analytics.log`, `~/Library/Application Support/WARP/update.log`

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Build fails: "icon.ico not found" | Run `python assets/generate_icon.py` to create icons |
| NSIS not found (Windows) | Install NSIS from https://nsis.sourceforge.io/ |
| create-dmg not found (macOS) | Run `npm install -g create-dmg` |
| Kdrive upload fails | Verify URL is public HTTP (not auth-protected) or implement auth in updater.py |
| App doesn't auto-update | Check `config.json` `kdrive_releases_url` is reachable; verify network; check update.log |

---

## Security Notes

- **Checksums**: Always verify SHA256 checksums for downloaded installers (done automatically by updater.py)
- **Kdrive Access**: Ensure Kdrive releases folder is read-only to public (prevent tampering)
- **Code Signing** (Optional macOS): For production, sign app bundle with codesign to avoid Gatekeeper warnings

---

## Next Steps

- Set up CI/CD to automate build + publish (GitHub Actions, etc.)
- Implement dashboard for analytics visualization
- Add staged rollout (gradual % of users get new version)

