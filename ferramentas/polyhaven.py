# Texturas, céus e objetos livres (CC0) do Poly Haven
import json, os, sys, urllib.request
dst, quem = sys.argv[1:3]; os.makedirs(dst, exist_ok=True)
pega = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'racha/0.1'}), timeout=90).read()
api = lambda p: json.loads(pega('https://api.polyhaven.com/' + p))
def salva(u, a): os.makedirs(os.path.dirname(a), exist_ok=True); open(a, 'wb').write(pega(u))
def escolhe(tipo, des, pal): ids = list(api('assets?t=' + tipo)); r = [d for d in des if d in ids]; return r + [i for p in pal for i in ids if p in i and i not in r]
def tenta(f, *a):
    try: f(*a)
    except Exception as e: print('AVISO', a[0], repr(e)[:200])
def ceu(n, des, pal): i = escolhe('hdris', des, pal)[0]; salva(api('files/' + i)['hdri']['1k']['hdr']['url'], f'{dst}/{n}.hdr'); print('CEU', n, i)
def mat(n, des, pal):
    i = escolhe('textures', des, pal)[0]; f = api('files/' + i); print('MATERIAL', n, i)
    for k, s in (('Diffuse', 'cor'), ('nor_gl', 'nor'), ('Rough', 'rug')): salva(f[k]['1k']['jpg']['url'], f'{dst}/{n}_{s}.jpg')
def obj(n, des, pal): i = escolhe('models', des, pal)[0]; g = api('files/' + i)['gltf']['1k']['gltf']; salva(g['url'], f'{dst}/obj/{n}/m.gltf'); [salva(v['url'], f'{dst}/obj/{n}/{c}') for c, v in g['include'].items()]; print('OBJETO', n, i)
tenta(ceu, 'noite', ['cobblestone_street_night', 'hansaplatz', 'shanghai_bund'], ['night'])
if quem == 'cenario':
    tenta(ceu, 'campo', ['moonless_golf', 'dikhololo_night', 'rogland_clear_night'], ['night']); tenta(ceu, 'porto', ['shanghai_bund', 'moonless_golf'], ['night']); tenta(ceu, 'tarde', ['venice_sunset', 'the_sky_is_on_fire'], ['sunset']); tenta(ceu, 'oficina', ['autoshop_01', 'machine_shop_02', 'garage'], ['garage', 'workshop'])
    for a in (('asfalto', ['asphalt_02', 'asphalt_04'], ['asphalt']), ('concreto', ['concrete_wall_006', 'concrete_wall_008'], ['concrete_wall']), ('tijolo', ['red_brick_03', 'brick_wall_006'], ['brick']), ('reboco', ['plastered_wall_02', 'beige_wall_001', 'painted_plaster_wall'], ['plaster']), ('piso', ['garage_floor', 'concrete_floor_02'], ['concrete_floor']), ('terra', ['red_laterite_soil_stones', 'red_dirt_mud_01', 'dirt_floor'], ['dirt', 'soil', 'mud']), ('grama', ['leafy_grass', 'aerial_grass_rock', 'brown_mud_leaves_01'], ['grass']), ('chapa', ['corrugated_iron_02', 'rusty_metal_02'], ['metal'])): tenta(mat, *a)
    for a in (('tambor', ['Barrel_01', 'barrel_03'], ['barrel']), ('ferramentas', ['metal_tool_chest'], ['tool_chest']), ('caixas', ['cardboard_box_01', 'wooden_crate_02'], ['crate', 'box'])): tenta(obj, *a)
    def fonte(n): salva(f"https://raw.githubusercontent.com/google/fonts/main/ofl/{n.split('-')[0].lower()}/{n}.ttf", f'{dst}/{n}.ttf')
    for n in ('BarlowCondensed-ExtraBoldItalic', 'BarlowCondensed-Bold', 'Barlow-SemiBold'): tenta(fonte, n)
