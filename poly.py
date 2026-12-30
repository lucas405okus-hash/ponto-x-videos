# Poly Haven (CC0): texturas, ceu e vasos
import json,os,sys,urllib.request
d=os.path.expanduser('~/ph'); os.makedirs(d,exist_ok=True)
def pega(u): return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'blender-short/0.1'}),timeout=120).read()
def api(p): return json.loads(pega('https://api.polyhaven.com/'+p))
def salva(u,a):
    if not os.path.exists(a): os.makedirs(os.path.dirname(a),exist_ok=True); open(a,'wb').write(pega(u))
def esc(t,des,pal):
    ids=list(api('assets?t='+t)); return [x for x in des if x in ids]+[i for i in ids if any(p in i for p in pal) and i not in des]
T={'pedra':(['cobblestone_floor_04','cobblestone_floor_08','cobblestone_05'],['cobble']),'cal':(['white_rough_plaster','painted_plaster_wall','white_plaster_02'],['plaster']),
'telha':(['clay_floor_001','terracotta','red_clay'],['clay','terracotta']),'terra':(['brown_mud_leaves_01','forrest_ground_01'],['ground']),'madeira':(['green_rough_planks','blue_painted_planks','painted_wooden_planks'],['planks'])}
for n,(a,b) in T.items():
    if os.path.exists(f'{d}/{n}_ok'): continue
    try:
        i=esc('textures',a,b)[0]; f=api('files/'+i); print('TEX',n,i)
        for m,k in (('cor','Diffuse'),('nor','nor_gl'),('rug','Rough'),('alt','Displacement')):
            if k in f: salva(f[k]['2k']['jpg']['url'],f'{d}/{n}_{m}.jpg')
        open(f'{d}/{n}_ok','w').write(i)
    except Exception as e: print('AVISO',n,repr(e)[:150])
if not os.path.exists(d+'/ceu.hdr'):
    c=esc('hdris',['belfast_sunset_puresky','qwantani_sunset_puresky','kloofendal_43d_clear_puresky'],['sunset']); print('CEU',c[:8]); salva(api('files/'+c[0])['hdri']['2k']['hdr']['url'],d+'/ceu.hdr')
for k,des in enumerate((['potted_plant_01','potted_plant_02','potted_plant_04'],['potted_plant_04','potted_plant_02'],['watering_can_metal_01','wooden_bucket_01'])):
    p=f'{d}/obj{k}'
    if os.path.exists(p+'/m.gltf'): continue
    try:
        i=esc('models',des,['potted'])[0]; g=api('files/'+i)['gltf']['1k']['gltf']; print('OBJ',k,i)
        for c,v in g['include'].items(): salva(v['url'],f'{p}/{c}')
        salva(g['url'],p+'/m.gltf')
    except Exception as e: print('AVISO',k,repr(e)[:150])
