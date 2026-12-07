# -*- mode: python ; coding: utf-8 -*-
# Đóng gói một file thực thi:  pyinstaller clusterlab.spec
# configs/ và datasets/ được nhúng vào gói; shared/paths.py tìm chúng qua sys._MEIPASS.

a = Analysis(
    ["run_clusterlab.py"],
    pathex=["src"],
    binaries=[],
    datas=[("configs", "configs"), ("datasets", "datasets")],
    hiddenimports=[],
    hookspath=[],
    runtime_hooks=[],
    excludes=["tkinter", "pytest"],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="ClusterLab",
    debug=False,
    strip=False,
    upx=False,
    console=False,
)
