#!/usr/bin/env python3
from pathlib import Path
import json, platform, urllib.request, zipfile, stat, shutil

ROOT = Path('/sdcard/Documents/Fabrick/Fabrick-Hermes/02_proyectos/fabrick-commerce-lite')
PB_DIR = ROOT / 'pocketbase'
BIN_DIR = Path('/data/user/0/com.hermesagent.android/files/home/FabrickAgentVault/bin')
PB_DIR.mkdir(parents=True, exist_ok=True)
BIN_DIR.mkdir(parents=True, exist_ok=True)
arch = platform.machine().lower()
asset_arch = 'arm64' if arch in ('aarch64', 'arm64') else 'amd64'
api = 'https://api.github.com/repos/pocketbase/pocketbase/releases/latest'
with urllib.request.urlopen(api, timeout=60) as r:
    release = json.load(r)
needle = f'linux_{asset_arch}.zip'
asset = next((item for item in release.get('assets', []) if needle in item.get('name', '')), None)
if not asset:
    raise SystemExit(f'No encontré asset {needle}')
zip_path = PB_DIR / asset['name']
print(f'Descargando {asset["browser_download_url"]}')
urllib.request.urlretrieve(asset['browser_download_url'], zip_path)
with zipfile.ZipFile(zip_path) as z:
    z.extractall(PB_DIR)
local_pb = PB_DIR / 'pocketbase'
home_pb = BIN_DIR / 'pocketbase'
shutil.copy2(local_pb, home_pb)
for pb in (local_pb, home_pb):
    pb.chmod(pb.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
print(f'PocketBase instalado para datos: {local_pb}')
print(f'PocketBase ejecutable Android: {home_pb}')
