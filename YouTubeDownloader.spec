# -*- mode: python ; coding: utf-8 -*-
# Build with:  pyinstaller --noconfirm YouTubeDownloader.spec
# Bundles bin/ffmpeg.exe so the app can merge video and audio on a machine
# that has no ffmpeg installed.

import os

binaries = []
for name in ('ffmpeg.exe', 'ffprobe.exe'):
    path = os.path.join('bin', name)
    if os.path.exists(path):
        binaries.append((path, 'bin'))

a = Analysis(
    ['gui_main.py'],
    pathex=[],
    binaries=binaries,
    datas=[],
    hiddenimports=['curl_cffi'],
    hookspath=[],
    runtime_hooks=[],
    excludes=['tkinter', 'PyQt6.QtWebEngineCore', 'PyQt6.QtQuick', 'PyQt6.Qt3DCore'],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='YouTubeDownloader',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    runtime_tmpdir=None,
    console=False,
)
