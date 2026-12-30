"""Модели Poly Haven (CC0) в формате glTF, текстуры 1k: python assets.py food_apple_01 food_lime_01"""
import json, sys, urllib.request
from pathlib import Path
A = Path(__file__).parent / "assets"
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "ad-video-tool/1.0"}), timeout=60).read()
for name in sys.argv[1:]:
    f = json.loads(get(f"https://api.polyhaven.com/files/{name}"))["gltf"]["1k"]["gltf"]
    d = A / name; d.mkdir(parents=True, exist_ok=True)
    (d / f"{name}.gltf").write_bytes(get(f["url"]))
    for rel, x in f["include"].items():
        p = (d / rel).resolve(); assert d.resolve() in p.parents
        p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(get(x["url"]))
    print(name, "ok")
