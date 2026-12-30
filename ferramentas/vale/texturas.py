# texturas.py <bruto> <recursos/vale>: matrizes de textura do terreno e da obra e os dois céus.
# Tudo em RGB de 4 bits por ponto no aparelho: cor, e normal xy + rugosidade no azul.
import sys, os, numpy as np
from PIL import Image, ImageFilter
bruto, sai = sys.argv[1:3]; os.makedirs(sai, exist_ok=True); T = bruto + "/texturas/"
def imp(arq, tipo="texture", **k):
    p = {"compress/mode": 2, "mipmaps/generate": "true", "compress/normal_map": 2, "detect_3d/compress_to": 0, "process/size_limit": 4096} | k
    if tipo != "texture": p.pop("compress/normal_map"); p.pop("detect_3d/compress_to"); p.pop("process/size_limit")
    t = {"texture": "CompressedTexture2D", "2d_array_texture": "CompressedTexture2DArray"}[tipo]
    open(f"{sai}/{arq}.import", "w").write(f'[remap]\n\nimporter="{tipo}"\ntype="{t}"\n\n[deps]\n\nsource_file="res://fps/recursos/vale/{arq}"\n\n[params]\n\n' + "\n".join(f"{a}={b}" for a, b in p.items()) + "\n")
le = lambda n, l=1024, m="RGB": np.asarray(Image.open(T + n + ".jpg").convert(m).resize((l, l), Image.LANCZOS)).astype(np.float32) / 255
lum = lambda a: (a @ np.array([.3, .59, .11], np.float32))[..., None]
def matriz(nome, camadas, col, l=1024):
    lin = -(-len(camadas) // col); C = Image.new("RGB", (col * l, lin * l)); N = Image.new("RGB", (col * l, lin * l))
    for k, (t, sat, mult, contraste, ao) in enumerate(camadas):
        c = le(t + "_cor", l); y = lum(c); c = (y + (c - y) * sat) * np.array(mult, np.float32); med = c.mean((0, 1)); c = med + (c - med) * contraste
        # tira manchas grandes: é o que denuncia a repetição ao longe
        g = np.asarray(Image.fromarray((np.tile(c, (3, 3, 1))[l // 2:-l // 2 or None, l // 2:-l // 2 or None].clip(0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(l // 9))).astype(np.float32)[l // 2:l // 2 + l, l // 2:l // 2 + l] / 255
        c = c - (g - g.mean((0, 1))) * .55; o = le(t + "_ao", l, "L")[..., None]; c = c * (1 - ao + ao * o)
        n = le(t + "_nor", l); r = le(t + "_rug", l, "L"); n = np.dstack([n[..., 0], n[..., 1], r])
        p = (k % col * l, k // col * l); C.paste(Image.fromarray((c.clip(0, 1) * 255).astype(np.uint8)), p); N.paste(Image.fromarray((n * 255).astype(np.uint8)), p); print(nome, k, t, c.mean((0, 1)).round(2))
    C.save(f"{sai}/{nome}_cor.jpg", quality=90, subsampling=0); N.save(f"{sai}/{nome}_nor.jpg", quality=92, subsampling=0)
    for a in ("cor", "nor"): imp(f"{nome}_{a}.jpg", "2d_array_texture", **{"slices/horizontal": col, "slices/vertical": lin})
def hdr(a):
    d = open(a, "rb").read(); i = d.index(b"\n\n") + 2; f = d.index(b"\n", i); _, h, _, w = d[i:f].split(); h, w = int(h), int(w); b = np.frombuffer(d, np.uint8, offset=f + 1); o = np.empty((h, 4, w), np.uint8); p = 0
    for y in range(h):
        p += 4
        for c in range(4):
            x = 0
            while x < w:
                n = int(b[p])
                if n > 128: o[y, c, x:x + n - 128] = b[p + 1]; x += n - 128; p += 2
                else: o[y, c, x:x + n] = b[p + 1:p + 1 + n]; x += n; p += 1 + n
    e = o[:, 3].astype(np.float32); return o[:, :3].transpose(0, 2, 1) * np.ldexp(1.0, (e - 136).astype(int))[..., None].astype(np.float32)
if __name__ == "__main__":
    matriz("terreno", [("forrest_ground_01", 1.05, (.62, .70, .50), 1.15, .7), ("brown_mud_leaves_01", .72, (.72, .74, .72), 1.1, .7), ("rocky_trail", .62, (.80, .80, .80), 1.15, .8),
        ("rock_face_03", .42, (.95, .98, 1.02), 1.25, .9), ("ganges_river_pebbles", .85, (.80, .80, .78), 1.05, .9), ("grass_path_2", .7, (.80, .80, .80), 1.1, .7)], 3)
    matriz("obra", [("exterior_wall_cladding_03", .7, (1.1, 1.12, 1.16), 1.1, .6), ("box_profile_metal_sheet", 0, (2.6, 2.6, 2.6), 1.5, .8), ("concrete_wall_007", .55, (1.05, 1.06, 1.12), 1.1, .6), ("concrete_floor_worn_001", .5, (1.35, 1.33, 1.28), 1.4, .6),
        ("blue_metal_plate", 0, (2.6, 2.6, 2.6), 1.5, .6), ("metal_plate", .15, (1.7, 1.7, 1.7), 1.1, .8), ("worn_corrugated_iron", .5, (1.15, 1.13, 1.1), 1.1, .8), ("painted_metal_shutter", .2, (1.2, 1.2, 1.2), 1.1, .7)], 4)
    for nome, a in [("ceu_tarde", "table_mountain_2_puresky"), ("ceu_manha", "kloofendal_misty_morning_puresky")]:
        c = hdr(f"{bruto}/ceus/{a}.hdr"); y = lum(c)[..., 0]; s = np.asarray(Image.fromarray(y).filter(ImageFilter.GaussianBlur(3)) if False else y); iy, ix = np.unravel_index(s.argmax(), s.shape); h, w = s.shape
        med = np.minimum(y[: int(h * .47)], 4 * np.median(y[:h // 2])).mean(); c = c / med * .5; yl = lum(c); c = yl + (c - yl) * (.55 if nome == 'ceu_tarde' else .9); c = c[: int(h * .515)]; x = c / (1 + c)
        Image.fromarray((np.sqrt(x).clip(0, 1) * 255 + .5).astype(np.uint8)).save(f"{sai}/{nome}.png", optimize=True); imp(nome + ".png", **{"compress/mode": 0, "mipmaps/generate": "false"})
        print("CEU", nome, a, "sol az", round((ix / w - .5) * 360, 1), "alt", round((.5 - iy / h) * 180, 1), "max", float(c.max()).__round__(1), "cor sol", '')
