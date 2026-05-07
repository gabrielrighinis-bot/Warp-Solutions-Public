# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec file for WARP - I Am Speed
Entry point: launcher.py (single-process: server + splash + interface)
"""

import os
from pathlib import Path

PROJECT_ROOT = os.path.abspath(os.getcwd())


a = Analysis(
    ['launcher.py'],
    pathex=[
        PROJECT_ROOT,
        os.path.join(PROJECT_ROOT, 'src'),
    ],
    binaries=[],
    datas=[
        ('src/core', 'core'),
        ('src/backend', 'backend'),
        ('src/frontend', 'frontend'),
        ('config', 'config'),
        ('templates', 'templates'),
        ('assets', 'assets'),
    ],
    hiddenimports=[
        'core',
        'core.updater',
        'core.analytics',
        'core.generation_queue',
        
        'backend',
        'backend.serveur',
        
        'frontend',
        'frontend.interface',
        'frontend.splash_screen',
        
        'src',
        'src.core',
        'src.core.updater',
        'src.core.analytics',
        'src.core.generation_queue',
        'src.backend',
        'src.backend.serveur',
        'src.frontend',
        'src.frontend.interface',
        'src.frontend.splash_screen',
        
        'customtkinter',
        'tkinter',
        'tkinter.filedialog',
        'flask',
        'flask_cors',
        'werkzeug',
        'werkzeug.serving',
        'requests',
        'PIL',
        'PIL.Image',
        'PIL.ImageTk',
        'ollama',
        'pdfkit',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='WARP',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['assets/icon.ico'],
    version='assets/version_info.txt',
)
