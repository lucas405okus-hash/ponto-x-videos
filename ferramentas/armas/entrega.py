# Põe o resultado do Blender no jogo: python3 entrega.py original.glb pasta_saida jogo/fps/recursos/armas
import subprocess, sys, os
from PIL import Image
orig, sai, dst = sys.argv[1:]; os.makedirs(dst, exist_ok=True); aqui = os.path.dirname(os.path.abspath(__file__))
subprocess.run([sys.executable, aqui + "/monta.py", orig, sai, dst + "/armas.glb"], check=True)
TEX = '[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\n\nsource_file="res://fps/recursos/armas/%s"\n\n[params]\n\ncompress/mode=2\ncompress/normal_map=%d\nmipmaps/generate=true\ndetect_3d/compress_to=0\n'
for n in ("bracos", "pistol", "assualt", "lmg", "shotgun", "rifle"):
    for de, para in (("cor", "cor.jpg"), ("orm", "orm.jpg"), ("nor", "normal.png")):
        im = Image.open(f"{sai}/{n}_{de}.png").convert("RGB"); a = f"{n}_{para}"; im.save(f"{dst}/{a}", **(dict(quality=93, subsampling=0) if para.endswith("jpg") else dict(optimize=True))); open(f"{dst}/{a}.import", "w").write(TEX % (a, 1 if de == "nor" else 2))
open(dst + "/armas.glb.import", "w").write('[remap]\n\nimporter="scene"\nimporter_version=1\ntype="PackedScene"\n\n[deps]\n\nsource_file="res://fps/recursos/armas/armas.glb"\n\n[params]\n\nmeshes/ensure_tangents=true\nmeshes/generate_lods=false\nmeshes/create_shadow_meshes=false\nmeshes/light_baking=0\nanimation/import=true\nanimation/fps=30\nanimation/trimming=false\nanimation/remove_immutable_tracks=true\nmaterials/extract=0\ngltf/naming_version=2\n')
