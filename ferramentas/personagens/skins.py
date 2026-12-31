"""python3 skins.py <pasta dos .glb>: grava <nome>_<skin>.png trocando as cores da paleta de cada personagem"""
import sys, json, struct, io, numpy as np
from PIL import Image
P = sys.argv[1]
# papel de cada cor original
PAPEL = {(45,48,60):"base",(59,63,77):"base",(50,54,63):"base",(42,46,58):"base",(38,41,51):"base",(45,48,59):"base",(58,114,216):"base",
 (68,74,90):"placa",(59,63,76):"placa",(59,63,75):"placa",(58,63,79):"placa",(89,96,115):"placa",(52,56,69):"placa",(30,63,143):"placa",
 (233,238,245):"claro",(246,234,216):"claro",(244,240,234):"claro",(255,132,32):"destaque",(240,122,42):"destaque",(255,106,31):"destaque",
 (47,143,176):"detalhe",(23,163,196):"detalhe",(74,48,36):"couro",(138,82,48):"couro",(47,227,255):"luz",(255,90,48):"luz",(46,199,232):"luz",
 (35,37,45):"escuro",(31,33,41):"escuro",(34,36,44):"escuro",(29,31,38):"escuro",(31,34,43):"escuro"}
h = lambda s: tuple(int(s[i:i+2], 16) for i in (0, 2, 4))
SKINS = {
 "noite":    dict(base="2a2440", placa="4a3f78", claro="b9aef0", destaque="a45cff", detalhe="6d4fd0", couro="2b2338", luz="c78bff", escuro="17141f", cabelo="8d7bd8"),
 "sakura":   dict(base="f3dbe6", placa="e58fb4", claro="fff6fa", destaque="ff6fa5", detalhe="f7a8c6", couro="9a5a72", luz="ff9ccb", escuro="5a3a4c", cabelo=None),
 "imperial": dict(base="1f2f5c", placa="34508f", claro="f2ead2", destaque="d9a93a", detalhe="b98724", couro="4a2f22", luz="ffd66b", escuro="141b30", cabelo=None),
 "deserto":  dict(base="8c7350", placa="b39a6e", claro="efe2c4", destaque="1f9c93", detalhe="2bb8ad", couro="5d4029", luz="5ff0df", escuro="3a3126", cabelo=None),
}
for n in ("lince", "falcao", "marreta", "faisca"):
    b = open(f"{P}/{n}.glb", "rb").read(); l = struct.unpack("<I", b[12:16])[0]; g = json.loads(b[20:20 + l]); d = b[28 + l:]; v = g["bufferViews"][g["images"][0]["bufferView"]]; o = v.get("byteOffset", 0)
    im = np.asarray(Image.open(io.BytesIO(d[o:o + v["byteLength"]])).convert("RGB")).astype(int); k = np.array(list(PAPEL)); papel = list(PAPEL.values())
    for s, c in SKINS.items():
        r = im.copy(); z = r[400:600].reshape(-1, 3); q = np.abs(z[:, None] - k[None]).max(2); i = q.argmin(1); ok = (q.min(1) < 7) & (z.sum(1) > 0)
        novo = np.array([h(c[p]) for p in papel]); z[ok] = novo[i[ok]]; r[400:600] = z.reshape(200, 1024, 3)
        if c["cabelo"]:
            t = r[256:384, 512:768].astype(float); lu = t.mean(2, keepdims=True) / 255; m = t.sum(2) > 0; cor = np.array(h(c["cabelo"]), float); x = np.where(lu > .8, cor + (255 - cor) * (lu - .8) / .2 * .8, cor * (lu / .8) ** .8); t[m] = x[m]; r[256:384, 512:768] = t
        Image.fromarray(r.astype(np.uint8)).quantize(256, dither=Image.Dither.NONE).save(f"{P}/{n}_{s}.png", optimize=True)
    print(n, "ok")
