# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['src\\frontend\\interface.py'],
    pathex=[],
    binaries=[],
    datas=[('src/core', 'core'), ('config', 'config'), ('templates', 'templates')],
    hiddenimports=['core', 'core.updater', 'core.analytics', 'core.generation_queue', 'customtkinter', 'requests', 'PIL'],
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
    icon=['assets\\WARP_launcher_icon.png'],
)

