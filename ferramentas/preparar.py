# Junta o cenário oficial, os braços animados, o que veio do Poly Haven e o nosso código numa pasta só.
import glob, os, re, shutil, sys
from PIL import Image
tps, fps, baixado, jogo, obra = sys.argv[1:]
shutil.copytree(tps, obra, dirs_exist_ok=True, ignore=shutil.ignore_patterns(".git", ".github", "*.blend", "*.blend.import", "screenshots"))
for a in ["main", "menu/menu.gd", "menu/menu.gd.uid", "menu/menu.tscn", "menu/experiment.hdr", "menu/experiment.hdr.import", "menu/menu_intro_music.ogg", "menu/menu_intro_music.ogg.import",
          "player/player.tscn", "player/player.gd", "player/player.gd.uid", "player/player_input.gd", "player/player_input.gd.uid", "level/debug.gd", "level/debug.gd.uid", "level/geometry/giprobe_data.res"] + glob.glob(obra + "/level/level.GPU*"):
    c = a if a.startswith(obra) else os.path.join(obra, a)
    shutil.rmtree(c) if os.path.isdir(c) else (os.path.exists(c) and os.remove(c))
shutil.copytree(jogo, obra, dirs_exist_ok=True)
rec = obra + "/fps/recursos"; os.makedirs(rec, exist_ok=True)
for a in ["player/fps_demo_arms.glb", "textures/muzzle_flash_fps_1.png", "textures/decal_bullethole_1.png", "sfx/weapons/pistol.wav", "sfx/weapons/smg.wav", "sfx/weapons/reload.wav", "sfx/weapons/no_bullets.wav", "sfx/weapons/change_weapon.wav"]:
    shutil.copy(f"{fps}/resources/{a}", rec)
Image.open(f"{fps}/resources/textures/fps_demo_texture.png").convert("RGB").resize((64, 64), 0).save(rec + "/fps_demo_texture.png")
for a in glob.glob(baixado + "/*.*"): shutil.copy(a, rec)
if os.path.exists(rec + "/ceu.hdr"):
    open(rec + "/ceu.hdr.import", "w").write('[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\n\nsource_file="res://fps/recursos/ceu.hdr"\n\n[params]\n\ncompress/mode=0\nmipmaps/generate=true\n')
# cenário: tira o que é só de computador ou de rede
p = obra + "/level/level.tscn"; t = open(p).read(); blocos = re.split(r"(?m)^(?=\[)", t); fica = []
fora = {"MultiplayerSpawner", "VoxelGI", "Debug", "Camera3D", "GPUParticlesCollisionSDF3D"}
for b in blocos:
    m = re.match(r'\[node name="([^"]+)"', b)
    if m and m[1] in fora: continue
    if b.startswith("[ext_resource") and any(x in b for x in ("giprobe_data", "debug.gd", "GPUParticlesCollision")): continue
    fica.append(b)
open(p, "w").write("".join(fica))
# texturas no tamanho de celular
n = 0
for a in glob.glob(obra + "/**/*.import", recursive=True):
    s = open(a).read()
    if 'importer="texture"' in s and "process/size_limit=0" in s:
        open(a, "w").write(s.replace("process/size_limit=0", "process/size_limit=1024")); n += 1
print("PREPARADO", n, "texturas limitadas")
# lista do que entra no APK (tree shaking: só o que o jogo usa)
lista = ["res://" + os.path.relpath(a, obra) for a in glob.glob(obra + "/fps/**/*.*", recursive=True) if not a.endswith((".import", ".uid", ".py", ".txt", ".md"))]
lista += ["res://level/level.tscn", "res://level/level.lmbake", "res://menu/settings.gd", "res://default_bus_layout.tres", "res://player/audio/step.wav", "res://player/audio/jump.wav", "res://player/audio/land.wav", "res://enemies/red_robot/audio/explosion.wav", "res://enemies/red_robot/red_robot.tscn", "res://player/model/player.glb", "res://icon.png"]
# segue tudo o que os textos citam (o exportador não enxerga preload dentro de script)
vistos, fila = set(), list(lista)
while fila:
    a = fila.pop()
    if a in vistos: continue
    vistos.add(a); c = obra + "/" + a[6:]
    if a.endswith((".gd", ".tscn", ".tres", ".gdshader", ".gdshaderinc")) and os.path.exists(c):
        for r in re.findall(r'"(res://[^"%]+\.\w+)"', open(c, errors="ignore").read()):
            if os.path.isfile(obra + "/" + r[6:]): fila.append(r)
            elif "ResourceLoader" not in r: print("CITADO E AUSENTE", r, "em", a)
lista = vistos
cfg = open(jogo + "/../ferramentas/export_presets.cfg").read()
cfg = cfg.replace("@LISTA@", ", ".join('"%s"' % x for x in sorted(set(lista)))).replace("@CODIGO@", os.environ.get("GITHUB_RUN_NUMBER", "1"))
open(obra + "/export_presets.cfg", "w").write(cfg)
