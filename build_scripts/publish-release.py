#!/usr/bin/env python3
"""
Script to publish release to Kdrive
Uploads installers and updates versions.json
"""

import os
import sys
import json
import argparse
import hashlib
from pathlib import Path
from datetime import datetime

print("""
ðŸš€ WARP Publish Release Script (MVP)
====================================

NOTE: This is a MVP (Minimum Viable Product) version.
For production, integrate with:
  - Kdrive API authentication
  - Automated upload verification
  - Rollback mechanisms
  - CI/CD pipeline (GitHub Actions, etc.)

Current implementation is MANUAL or placeholder for future automation.
""")

def get_file_sha256(filepath):
    """Calculate SHA256 of a file"""
    sha256_hash = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            sha256_hash.update(chunk)
    return sha256_hash.hexdigest()

def main():
    parser = argparse.ArgumentParser(description="Publish WARP release to Kdrive")
    parser.add_argument("--version", required=True, help="Version to publish (e.g., 1.0.1)")
    parser.add_argument("--kdrive-url", required=True, help="Base Kdrive URL (e.g., https://kdrive.example.com/WARP-releases)")
    parser.add_argument("--dry-run", action="store_true", help="Simulate without uploading")
    args = parser.parse_args()
    
    version = args.version
    kdrive_url = args.kdrive_url
    
    # Find dist folder
    dist_path = Path(__file__).resolve().parent.parent / "dist"
    
    if not dist_path.exists():
        print(f"âŒ dist/ folder not found: {dist_path}")
        print("   Run: python build_scripts/build-all.py")
        sys.exit(1)
    
    # Collect files to publish
    files_info = {}
    
    for platform_name, file_pattern in [("windows", "WARP-setup-*.exe"), ("macos", "WARP-*.dmg")]:
        matching_files = list(dist_path.glob(file_pattern))
        
        # Filter for current version
        matching_files = [f for f in matching_files if version in f.name]
        
        if matching_files:
            filepath = matching_files[0]
            size_mb = filepath.stat().st_size / (1024 * 1024)
            sha256 = get_file_sha256(filepath)
            
            files_info[platform_name] = {
                "filename": filepath.name,
                "size_mb": round(size_mb, 1),
                "sha256": sha256,
                "filepath": filepath
            }
            print(f"âœ“ {platform_name}: {filepath.name} ({size_mb:.1f} MB)")
            print(f"  SHA256: {sha256}")
    
    if not files_info:
        print(f"âŒ No installers found for version {version} in {dist_path}")
        sys.exit(1)
    
    # Generate versions.json entry
    versions_entry = {
        version: {
            "release_date": datetime.now().isoformat(),
            "changelog": "See RELEASE_NOTES.md",
            "windows": files_info.get("windows", {}),
            "macos": files_info.get("macos", {}),
        }
    }
    
    print(f"\nðŸ“ Version entry to add to versions.json:")
    print(json.dumps(versions_entry, indent=2))
    
    print(f"\nðŸ“‹ Next steps (MANUAL - MVP version):")
    print(f"1. Upload files to {kdrive_url}/")
    for platform, info in files_info.items():
        print(f"   - {info['filename']} ({info['size_mb']} MB)")
    
    print(f"\n2. Update versions.json on Kdrive with above entry")
    print(f"3. Set 'latest' field to '{version}'")
    print(f"\n4. Test update: Run app â†’ should detect new version")
    
    if args.dry_run:
        print("\n(--dry-run mode: no actual upload performed)")
    else:
        print(f"\nâš ï¸  For automated upload, implement:")
        print(f"   - Kdrive API client (requests library)")
        print(f"   - Authentication (token/credentials)")
        print(f"   - Multipart file upload")
        print(f"   - versions.json merge logic")
    
    print(f"\nâœ… Manifest ready for release v{version}")
    print(f"ðŸ“ Files: {len(files_info)} platform(s)")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())

