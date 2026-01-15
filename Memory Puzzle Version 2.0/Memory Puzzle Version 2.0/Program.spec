# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['MemoryPuzzle2.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('click.wav', '.'),
        ('splash.wav', '.'),
        ('win.wav', '.'),
        ('best_times.json', '.'),
        ('settings.json', '.'),
    ],
    hiddenimports=[],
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
    name='Wheria',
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
    icon='Wheria.icns',
)
app = BUNDLE(
    exe,
    name='Wheria.app',
    icon='Wheria.icns',
    bundle_identifier=None,
    version='2.0',
)
