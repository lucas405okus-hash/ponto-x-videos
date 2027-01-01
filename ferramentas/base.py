# Apoio para o Blender. Coordenadas do jogo: X lado, Y altura, Z frente -> Blender (X, -Z, Y)
import bpy, bmesh, math, random
from mathutils import Matrix, Vector
P = lambda p: Vector((p[0], -p[2], p[1]))
CORES = {'pintura': (.5,.02,.02,0,.25), 'vidro': (.02,.025,.03,0,.05), 'cromo': (.8,.8,.82,1,.12), 'aluminio': (.45,.46,.48,1,.35), 'preto': (.012,.012,.013,0,.55), 'borracha': (.02,.02,.021,0,.85), 'farol': (1,.95,.85,0,.1), 'lanterna': (.6,.01,.01,0,.15), 'placa': (.7,.7,.66,0,.5), 'vermelho': (.45,.02,.02,0,.5), 'freio': (.3,.3,.31,1,.4), 'banco': (.03,.03,.035,0,.8), 'capacete': (.75,.75,.72,0,.2), 'macacao': (.05,.07,.16,0,.9),
  'concreto': (.35,.34,.32,0,.9), 'poste': (.12,.13,.14,.6,.5), 'madeira': (.14,.09,.06,0,.9), 'lampada': (1,.8,.5,0,.5), 'container': (.5,.5,.5,0,.5), 'laranja': (.8,.16,.02,0,.6), 'branco': (.75,.75,.75,0,.6), 'parede': (.4,.36,.32,0,.9), 'janela': (.03,.04,.05,0,.1), 'portao': (.22,.23,.24,.3,.5), 'moldura': (.5,.48,.44,0,.8), 'caixadagua': (.03,.14,.4,0,.5), 'toldo': (.3,.05,.04,0,.8), 'gente': (.5,.5,.5,0,.85), 'guindaste': (.5,.15,.03,.2,.5)}
def material(n):
    m = bpy.data.materials.get(n)
    if not m:
        m = bpy.data.materials.new(n); m.use_nodes = True; c = CORES.get(n, (.5,.5,.5,0,.5)); b = m.node_tree.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*c[:3], 1); b.inputs['Metallic'].default_value = c[3]; b.inputs['Roughness'].default_value = c[4]
        if n == 'pintura': b.inputs['Coat Weight'].default_value = 1
        if n in ('farol', 'lampada', 'lanterna'): b.inputs['Emission Color'].default_value = (*c[:3], 1); b.inputs['Emission Strength'].default_value = 2
        m.use_backface_culling = False
    return m
def limpa(): [bpy.data.objects.remove(o) for o in list(bpy.data.objects)] # mantém as extensões ligadas
limpa()
class Malha:
    def __init__(s): s.v, s.f, s.m, s.uv, s.mats = [], [], [], [], []
    def mat(s, n):
        if n not in s.mats: s.mats.append(n)
        return s.mats.index(n)
    def soma(s, vs, fs, m, uv=None): # vs em coordenadas do jogo; m nome ou função(centro)->nome
        b = len(s.v); s.v += [P(v) for v in vs]
        for f in fs:
            s.f.append([b+i for i in f]); c = [sum(vs[i][k] for i in f)/len(f) for k in range(3)]; s.m.append(s.mat(m(c) if callable(m) else m)); s.uv.append([uv[i] if uv else (0, 0) for i in f])
    def bm(s, bm, m, T=Matrix()): bm.verts.index_update(); s.soma([tuple(T @ v.co) for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], m); bm.free()
    def caixa(s, c, h, m, r=.006, rot=(0,0,0), seg=2): # meia-medida h, rot = (yaw, pitch, roll)
        b = bmesh.new(); bmesh.ops.create_cube(b, size=2)
        for v in b.verts: v.co = Vector((v.co.x*h[0], v.co.y*h[1], v.co.z*h[2]))
        r = min(r, min(h)*.95)
        if r > 0: bmesh.ops.bevel(b, geom=b.edges[:], offset=r, segments=seg, affect='EDGES', profile=.5)
        s.bm(b, m, Matrix.Translation(c) @ Matrix.Rotation(rot[0], 4, 'Y') @ Matrix.Rotation(rot[1], 4, 'X') @ Matrix.Rotation(rot[2], 4, 'Z'))
    def torno(s, c, pf, m, seg=32, eixo='x', rot=None): # perfil [(ao longo do eixo, raio)]
        vs, fs, n = [], [], len(pf)
        for i in range(seg):
            a = i/seg*math.tau; q, w = math.cos(a), math.sin(a)
            for x, r in pf: p = (x, q*r, w*r) if eixo == 'x' else (q*r, x, w*r) if eixo == 'y' else (q*r, w*r, x); p = tuple(rot @ Vector(p)) if rot else p; vs.append((c[0]+p[0], c[1]+p[1], c[2]+p[2]))
        for i in range(seg):
            for j in range(n-1): a, b = i*n+j, ((i+1)%seg)*n+j; fs.append((a, b, b+1, a+1))
        s.soma(vs, fs, m)
    def tubo(s, pts, r, m, seg=8): # r número ou lista
        vs, fs, n = [], [], len(pts); R = r if isinstance(r, (list, tuple)) else [r]*n
        for i, p in enumerate(pts):
            d = (Vector(pts[min(i+1, n-1)]) - Vector(pts[max(i-1, 0)])).normalized(); x = d.cross(Vector((0,0,1)) if abs(d.z) < .9 else Vector((1,0,0))).normalized(); y = d.cross(x)
            for k in range(seg): a = k/seg*math.tau; vs.append(tuple(Vector(p) + (x*math.cos(a) + y*math.sin(a))*R[i]))
        for i in range(n-1):
            for k in range(seg): a, b = i*seg+k, i*seg+(k+1)%seg; fs.append((a, b, b+seg, a+seg))
        fs += [list(range(seg))[::-1], [(n-1)*seg+k for k in range(seg)]]; s.soma(vs, fs, m)
    def objeto(s, nome, angulo=38, junta=True):
        me = bpy.data.meshes.new(nome); me.from_pydata(s.v, [], s.f); uv = me.uv_layers.new(name='UVMap')
        for n in s.mats: me.materials.append(material(n))
        for p, m, u in zip(me.polygons, s.m, s.uv):
            p.material_index = m
            for l, c in zip(p.loop_indices, u): uv.data[l].uv = c
        b = bmesh.new(); b.from_mesh(me)
        if junta: bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
        bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
        o = bpy.data.objects.new(nome, me); bpy.context.collection.objects.link(o); suaviza(o, angulo); return o
def ativa(o, *mais):
    bpy.ops.object.select_all(action='DESELECT')
    for x in (o, *mais): x.select_set(True)
    bpy.context.view_layer.objects.active = o
def suaviza(o, ang): ativa(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(ang))
def aplica(o):
    ativa(o)
    for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
def corta(o, c): # booleano exato
    m = o.modifiers.new('b', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; m.object = c; aplica(o); bpy.data.objects.remove(c)
def oclusao(objs, dist=.5, am=48, piso=True):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = am; sc.cycles.device = 'CPU'
    if not sc.world: sc.world = bpy.data.worlds.new('w')
    sc.world.light_settings.distance = dist; g = None
    if piso: bpy.ops.mesh.primitive_plane_add(size=20); g = bpy.context.object
    for o in objs:
        me = o.data; a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = a; me.color_attributes.render_color_index = 0; ativa(o); bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
    if g: bpy.data.objects.remove(g)
def exporta(arq, objs):
    ativa(*objs); bpy.ops.export_scene.gltf(filepath=arq, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_vertex_color='ACTIVE', export_animations=False, export_image_format='JPEG', export_jpeg_quality=85)
    print('EXPORTOU', arq, {o.name: sum(len(p.vertices)-2 for p in o.data.polygons) for o in objs if o.type == 'MESH'}, flush=True)
def foto(arq, olho, alvo, lente=50, am=40, hdr=None, res=(960, 540)):
    sc = bpy.context.scene; c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.collection.objects.link(c); c.location = P(olho); c.rotation_euler = (P(alvo) - P(olho)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lente; sc.camera = c
    sc.render.engine = 'CYCLES'; sc.cycles.samples = am; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = arq
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = w.node_tree; b = t.nodes.get('Background')
    if hdr: e = t.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(hdr); t.links.new(e.outputs[0], b.inputs[0])
    else: b.inputs[0].default_value = (.5,.55,.6,1)
    bpy.ops.render.render(write_still=True); bpy.data.objects.remove(c)
