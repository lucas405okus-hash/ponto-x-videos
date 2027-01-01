# Encolhe as texturas dentro dos GLB: uso  python3 encolhe.py pasta
import sys, glob, json, struct, io, os
from PIL import Image
for f in sorted(glob.glob(sys.argv[1]+'/*.glb')):
    b = open(f,'rb').read(); k = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+k]); d = b[28+k:]; nome = os.path.basename(f)[:-4]; eu = nome.startswith('p_eu'); g = nome[0] == 'g'
    im = {i['bufferView']: i for i in j['images']}; pele = {t['source'] for t in j['textures']}; novo = b''
    donos = {}
    for m in j['materials']:
        t = m.get('pbrMetallicRoughness', {}).get('baseColorTexture')
        if t: donos[j['textures'][t['index']]['source']] = m['name'].split('_')[0]
        t = m.get('normalTexture')
        if t: donos[j['textures'][t['index']]['source']] = 'normal'
    for n, v in enumerate(j['bufferViews']):
        x = d[v.get('byteOffset', 0):][:v['byteLength']]
        if n in im:
            i = im[n]; p = Image.open(io.BytesIO(x)); dono = donos.get(j['images'].index(i), 'x')
            L = {'pele': 512 if g else 2048 if eu else 1024, 'roupa': 512 if g else 1024, 'cabelo': 256 if g else 512, 'normal': 256 if g else 512}.get(dono, 128 if g else 256)
            if p.size[0] > L: p = p.resize((L, L*p.size[1]//p.size[0]), Image.LANCZOS)
            o = io.BytesIO(); alfa = p.mode == 'RGBA' and p.getextrema()[3][0] < 250
            if alfa: p.save(o, 'PNG', optimize=True); i['mimeType'] = 'image/png'
            else: p.convert('RGB').save(o, 'JPEG', quality=88); i['mimeType'] = 'image/jpeg'
            x = o.getvalue()
        novo += b'\0'*(-len(novo) % 4); v['byteOffset'] = len(novo); v['byteLength'] = len(x); novo += x
    novo += b'\0'*(-len(novo) % 4); j['buffers'][0]['byteLength'] = len(novo); s = json.dumps(j, separators=(',', ':')).encode(); s += b' '*(-len(s) % 4)
    open(f,'wb').write(struct.pack('<III', 0x46546C67, 2, 28+len(s)+len(novo))+struct.pack('<II', len(s), 0x4E4F534A)+s+struct.pack('<II', len(novo), 0x004E4942)+novo); print('ENCOLHE', nome, len(b)>>10, '->', os.path.getsize(f)>>10, 'KB')
