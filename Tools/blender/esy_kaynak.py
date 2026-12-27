"""Eşya atlasına girecek küçük Cycles çekimleri (tezgâh yığınları, menü yemekleri, dal kartları, klima/kasa cepheleri).
Kullanım: bl.sh -b -P esy_kaynak.py -- [ad ...]   Çıktı: /root/almanci_kaynak/ph/esy/ara/*.png"""
import bpy, math, os, random, sys
from mathutils import Vector as V, Euler
PH = '/root/almanci_kaynak/ph/esy/'; ARA = PH+'ara/'; os.makedirs(ARA, exist_ok=True); D = bpy.data
def bos():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 40; s.cycles.use_denoising = True; s.render.threads_mode = 'FIXED'; s.render.threads = 2; s.render.film_transparent = True; s.view_settings.view_transform = 'Standard'; s.render.image_settings.color_mode = 'RGBA'
    w = D.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, .97, .93, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75; s.world = w; return s
def gunes(g=1.6, r=(.5, .25, .4)): l = D.objects.new('g', D.lights.new('g', 'SUN')); l.data.energy = g; l.data.angle = .3; l.rotation_euler = r; bpy.context.scene.collection.objects.link(l)
def cek(ad, konum, hedef, px, orto=None, mercek=70):
    s = bpy.context.scene; c = D.objects.new('k', D.cameras.new('k')); s.collection.objects.link(c); c.location = konum; d = V(hedef)-V(konum); c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); c.data.lens = mercek
    if orto: c.data.type = 'ORTHO'; c.data.ortho_scale = orto
    if abs(d.x)+abs(d.y) < 1e-6: c.rotation_euler = (0, 0, 0)
    s.camera = c; s.render.resolution_x, s.render.resolution_y = px; s.render.filepath = ARA+ad+'.png'; bpy.ops.render.render(write_still=True)
def al(m): e = set(D.objects); bpy.ops.import_scene.gltf(filepath=f'{PH}mod/{m}/{m}.gltf'); return [o for o in D.objects if o not in e and o.type == 'MESH']
def mal(ad, renk, pur=.5, desen=None, r2=None, olc=20, kab=0, sss=0, **k):
    m = D.materials.new(ad); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*renk, 1); b.inputs['Roughness'].default_value = pur; b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.01, .005, .003)
    if desen:
        n = t.nodes.new('ShaderNodeTexNoise' if desen == 'gur' else 'ShaderNodeTexWave'); n.inputs['Scale'].default_value = olc; c = t.nodes.new('ShaderNodeTexCoord'); t.links.new(c.outputs['Object'], n.inputs['Vector']); r = t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*renk, 1); r.color_ramp.elements[1].color = (*r2, 1); r.color_ramp.elements[0].position = .4; r.color_ramp.elements[1].position = .62; t.links.new(n.outputs['Fac' if desen == 'gur' else 'Fac'], r.inputs[0]); t.links.new(r.outputs[0], b.inputs['Base Color'])
    if kab: n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = kab; u = t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .5; u.inputs['Distance'].default_value = .003; c = t.nodes.new('ShaderNodeTexCoord'); t.links.new(c.outputs['Object'], n.inputs['Vector']); t.links.new(n.outputs['Fac'], u.inputs['Height']); t.links.new(u.outputs[0], b.inputs['Normal'])
    for a, v in k.items(): b.inputs[a.replace('_', ' ')].default_value = v
    return m
def kure(r, yer=(0, 0, 0), olc=(1, 1, 1), m=None, rot=(0, 0, 0)): bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=r, location=yer, rotation=rot); o = bpy.context.object; o.scale = olc; bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
def kopya(o, yer, rot, k=1): c = o.copy(); bpy.context.scene.collection.objects.link(c); c.location = yer; c.rotation_euler = rot; c.scale = [s*k for s in o.scale]; return c

def yigin(i):
    s = bos(); s.cycles.samples = 24; gunes(2.2, (.6, .3, .2)); q = random.Random(i); s.render.film_transparent = False; bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, -.03)); bpy.context.object.data.materials.append(mal('z', (.08, .05, .03)))
    ad, m, r = [('elma', 'food_apple_01', .043), ('portakal', None, .043), ('limon', 'lemon', .036), ('domates', None, .040), ('nar', 'food_pomegranate_01', .048), ('patlican', None, .036), ('muz', 'bananas', .055), ('sogan', 'yellow_onion', .042)][i]
    if m:
        L = al(m); L = [o for o in L if 'bunch' in o.name] if ad == 'muz' else L[:1]; o = L[0]; [setattr(x, 'hide_render', True) for x in D.objects if x.type == 'MESH' and x.name != 'Plane']; bpy.context.view_layer.update(); o.data.transform(o.matrix_world.to_3x3().to_4x4()); o.parent = None; o.matrix_world.identity(); c = sum((V(b) for b in o.bound_box), V())/8
        o.data.transform(__import__('mathutils').Matrix.Translation(-c)); o.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 0; K = [o]
    elif ad == 'portakal': K = [kure(r, m=mal('p', (.86, .27, .015), .42, kab=600))]; K[0].hide_render = True
    elif ad == 'domates':
        K = [kure(r, olc=(1, 1, .82), m=mal('d', (.62, .025, .012), .22))]; K[0].hide_render = True
        g = mal('s', (.09, .2, .03), .6)
    else: K = [kure(r, olc=(1, 2.3, 1), m=mal('pt', (.045, .012, .05), .18))]; K[0].hide_render = True
    P = []
    for kat in range(3):
        a = r*(1.9 if ad not in ('patlican', 'muz') else 2.0); b = a*(2.0 if ad == 'patlican' else 1.5 if ad == 'muz' else .9); nx, ny = int(.62/a), int(.54/b)
        for x in range(-nx//2, nx//2+2):
            for y in range(-ny//2, ny//2+2):
                if kat and q.random() < .18+.2*kat: continue
                p = (x*a+(y % 2+kat)*a/2+q.gauss(0, r*.12), y*b+kat*b/3+q.gauss(0, r*.12), kat*r*1.25-abs(y)*0); R = (q.uniform(-.5, .5), q.uniform(-.5, .5), q.uniform(-.25, .25)) if ad in ('patlican', 'muz') else (q.uniform(-1.2, 1.2), q.uniform(-1.2, 1.2), q.uniform(0, 6.3)); c = kopya(K[0], p, R, q.uniform(.9, 1.1)); c.hide_render = False
                if ad == 'domates' and q.random() < .8:
                    for t in range(5): e = kure(r*.34, olc=(1, .25, .12), m=g); n = Euler(R).to_matrix(); aa = t*1.257; e.rotation_euler = (n @ Euler((0, .15, aa)).to_matrix()).to_euler(); e.location = V(p)+n @ V((r*.3*math.cos(aa), r*.3*math.sin(aa), r*.82))
                if ad == 'patlican': e = kure(r*.5, olc=(1, .8, 1), m=D.materials.get('yy') or mal('yy', (.12, .2, .05), .6)); e.location = V(p)+Euler(R).to_matrix() @ V((0, r*2.1, 0))
    cek(f'yigin{i}', (0, 0, 2), (0, 0, 0), (384, 320), .56)

def klima():
    s = bos(); gunes(.8, (.7, .2, .3)); [setattr(o, 'hide_render', o.name != 'exterior_aircon_unit') for o in al('exterior_aircon_unit')]; o = D.objects['exterior_aircon_unit']; o.location = (0, 0, 0); bpy.context.view_layer.update(); s.render.film_transparent = False
    P = [o.matrix_world @ v.co for v in o.data.vertices]; P = [p for p in P if p.z > -.02]; lo = [min(p[i] for p in P) for i in range(3)]; hi = [max(p[i] for p in P) for i in range(3)]; print('KLIMA', lo, hi, flush=True); c = [(a+b)/2 for a, b in zip(lo, hi)]; w, d, h = [b-a for a, b in zip(lo, hi)]
    kes('klima', c, w, d, h, 440)
def kes(ad, c, w, d, h, yog):
    cek(ad+'_on', (c[0], c[1]-3, c[2]), c, (int(w*yog), int(h*yog)), max(w, h)); cek(ad+'_yan', (c[0]-3, c[1], c[2]), c, (int(d*yog), int(h*yog)), max(d, h)); cek(ad+'_ust', (c[0], c[1], c[2]+3), c, (int(w*yog), int(d*yog)), max(w, d))
def kasa():
    s = bos(); gunes(.8, (.7, .2, .3)); o = al('plastic_crate_02')[0]; n = o.data.materials[0].node_tree; b = n.nodes['Principled BSDF']; t = b.inputs['Base Color'].links[0].from_socket; x = n.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[7].default_value = (.95, .06, .035, 1); n.links.new(t, x.inputs[6]); n.links.new(x.outputs[2], b.inputs['Base Color']); s.render.film_transparent = False; s.world.node_tree.nodes['Background'].inputs[1].default_value = 1.0
    P = [o.matrix_world @ v.co for v in o.data.vertices]; lo = [min(p[i] for p in P) for i in range(3)]; hi = [max(p[i] for p in P) for i in range(3)]; print('KASA', lo, hi, flush=True); c = [(a+b)/2 for a, b in zip(lo, hi)]; kes('kasa', c, *[b-a for a, b in zip(lo, hi)], 420)

def dal():
    for i, (m, n) in enumerate((('shrub_04', None), ('shrub_01', 'shrub_01_a'), ('periwinkle_plant', 'periwinkle_plant_01_LOD0'), ('periwinkle_plant', 'periwinkle_plant_02_LOD0'))):
        s = bos(); s.world.node_tree.nodes['Background'].inputs[1].default_value = 1.1; gunes(1.2, (.8, .2, .3)); L = al(m); o = D.objects[n] if n else L[0]; [setattr(x, 'hide_render', x != o) for x in L]; bpy.context.view_layer.update(); P = [o.matrix_world @ v.co for v in o.data.vertices]
        if i == 1: x0 = max(p.x for p in P); P = [p for p in P if p.x > x0-.42]
        lo = [min(p[k] for p in P) for k in range(3)]; hi = [max(p[k] for p in P) for k in range(3)]; c = [(a+b)/2 for a, b in zip(lo, hi)]; w, h = hi[0]-lo[0], hi[2]-lo[2]; f = 420/max(w, h); cek(f'dal{i}', (c[0], c[1]-3, c[2]), c, (int(w*f), int(h*f)), max(w, h))

def torna(prof, m, n=48, yer=(0, 0, 0)):
    me = D.meshes.new('t'); v = [(r*math.cos(2*math.pi*k/n), r*math.sin(2*math.pi*k/n), z) for r, z in prof for k in range(n)]; f = [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for i in range(len(prof)-1) for k in range(n)]; me.from_pydata(v, [], f); me.shade_smooth(); o = D.objects.new('t', me); o.location = yer; o.data.materials.append(m); bpy.context.scene.collection.objects.link(o); return o
def dilim(w, d, h, yer, m, rot=(0, 0, 0), r=.022, bol=3):
    bpy.ops.mesh.primitive_cube_add(size=1, location=yer, rotation=rot); o = bpy.context.object; o.scale = (w, d, h); bpy.ops.object.transform_apply(location=False, rotation=False); b = o.modifiers.new('b', 'BEVEL'); b.width = min(r, h*.48); b.segments = bol; bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
def tost():
    s = bos(); s.cycles.samples = 64; gunes(3, (.7, .3, .6)); ek = mal('e', (.72, .33, .07), .6, 'dal', (.20, .055, .012), 14, 90); n = ek.node_tree.nodes; n['Wave Texture'].inputs['Distortion'].default_value = 1.2; n['Color Ramp'].color_ramp.elements[0].position = .72; n['Color Ramp'].color_ramp.elements[1].position = .92
    ic = mal('i', (.9, .72, .42), .8, kab=120); kas = mal('k', (.98, .55, .06), .25, sss=.3); su = mal('s', (.40, .045, .02), .35, 'gur', (.62, .2, .12), 160); ye = mal('y', (.2, .42, .05), .4); q = random.Random(3)
    for grup, (dx, dy, rz) in enumerate(((0, 0, .1), (.05, .10, -.25))):
        z0 = .0 if grup == 0 else .0
        for z, m in ((.018, ek), (.092, ek)): dilim(.24, .13, .036, (dx, dy+.0, z0+z), m, (0, 0, rz), .016)
        dilim(.232, .124, .03, (dx, dy, z0+.055), kas, (0, 0, rz), .012)
        for k in range(9): a = -.1+k*.026; x, y = a, -.064; c, si = math.cos(rz), math.sin(rz); l = q.uniform(.008, .03); kure(.011, (dx+x*c-y*si, dy+x*si+y*c, z0+.045-l*.5), (1, .55, 1+l*60*.8), kas)
        for k in range(5): a = -.088+k*.044; x, y = a, -.058; c, si = math.cos(rz), math.sin(rz); o = torna([(0, 0), (.026, 0), (.026, .008), (0, .008)], su, 24, (dx+x*c-y*si, dy+x*si+y*c, z0+.062+.002*(k % 2))); o.rotation_euler = (.25, q.uniform(-.2, .2), 0)
    cek('tost', (-.28, -.75, .42), (.02, .03, .045), (560, 400), mercek=85)
def sucuk():
    s = bos(); s.cycles.samples = 64; gunes(3, (.7, .3, .6)); ka = mal('e', (.66, .30, .07), .55, 'gur', (.42, .15, .03), 9, 60); ic = mal('i', (.93, .78, .5), .85, kab=140); su = mal('s', (.40, .035, .015), .3, 'gur', (.66, .22, .13), 150); do = mal('d', (.72, .04, .02), .2); ye = mal('y', (.16, .38, .05), .45); q = random.Random(4)
    for z, a in ((.0, 0), (.062, .12)): o = kure(.1, (0, .012 if z else 0, .035+z), (1.75, .62, .33), ka, (a, 0, 0)); 
    kure(.098, (0, -.004, .064), (1.72, .60, .16), ic)
    for k in range(9): x = -.135+k*.034; o = torna([(0, 0), (.029, 0), (.031, .004), (.029, .009), (0, .009)], su, 28, (x, -.050+.03*(x/.15)**2, .062)); o.rotation_euler = (1.0+q.uniform(-.2, .2), q.uniform(-.3, .3), 0)
    for k in range(5): x = -.11+k*.055; o = torna([(0, 0), (.03, 0), (.03, .005), (0, .005)], do, 28, (x, -.038, .078)); o.rotation_euler = (.7, q.uniform(-.3, .3), 0)
    for k in range(14): kure(.016, (q.uniform(-.14, .14), -.056+q.uniform(0, .012), .056+q.uniform(-.006, .02)), (1.2, .5, .25), ye, (q.uniform(-1, 1), q.uniform(-1, 1), q.uniform(0, 3)))
    cek('sucuk', (-.18, -.8, .42), (0, 0, .052), (560, 340), mercek=80)
def ayran():
    s = bos(); s.cycles.samples = 64; gunes(3, (.7, .3, .6)); s.world.node_tree.nodes['Background'].inputs[1].default_value = 1.; ba = mal('b', (.80, .33, .15), .28, kab=70, Metallic=.75); ko = mal('k', (.95, .94, .9), .7, kab=220); torna([(0, 0), (.04, 0), (.048, .02), (.05, .06), (.042, .105), (.046, .12), (.044, .12), (.040, .105)], ba)
    for k in range(60): q = random.Random(k); a, r = q.uniform(0, 6.3), .038*q.random()**.5; kure(q.uniform(.006, .013), (r*math.cos(a), r*math.sin(a), .118+q.uniform(0, .012)*(1.4-r/.04)), (1, 1, .8), ko)
    bpy.ops.mesh.primitive_torus_add(major_radius=.028, minor_radius=.005, location=(.062, 0, .065), rotation=(1.57, 0, 0)); bpy.context.object.data.materials.append(ba); bpy.ops.object.shade_smooth(); cek('ayran', (-.12, -.7, .3), (.012, 0, .063), (360, 420), mercek=130)
def cay():
    s = bos(); s.cycles.samples = 80; gunes(3, (.7, .3, .6)); s.world.node_tree.nodes['Background'].inputs[1].default_value = 1.3; g = mal('c', (.62, .10, .012), .05, sss=.0); cam = mal('m', (.92, .95, .95), .03, Alpha=.22); be = mal('t', (.94, .92, .88), .2); ki = mal('r', (.65, .02, .015), .2)
    torna([(0, .012), (.021, .012), (.026, .022), (.0205, .048), (.0245, .076), (0, .076)], g); torna([(.0245, .076), (.0268, .096), (.0255, .097), (.0238, .077)], cam); torna([(0, .004), (.03, .004), (.05, .012)], be); torna([(.05, .012), (.057, .017), (.0565, .0185), (.049, .0135)], ki); dilim(.013, .013, .011, (.037, -.022, .017), be, (0, 0, .4), .001); dilim(.013, .013, .011, (.026, -.036, .016), be, (0, 0, 1), .001); cek('cay', (-.05, -.6, .27), (0, 0, .048), (420, 420), mercek=150)
def simitler():
    s = bos(); s.cycles.samples = 24; gunes(2.2, (.6, .3, .2)); s.render.film_transparent = False; bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, -.03)); bpy.context.object.data.materials.append(mal('z', (.10, .05, .02))); q = random.Random(2)
    hm = mal('h', (.40, .135, .025), .38, 'gur', (.23, .06, .012), 30); su = mal('su', (.85, .62, .33), .5); bpy.ops.mesh.primitive_torus_add(major_radius=.058, minor_radius=.018, major_segments=48, minor_segments=14); t = bpy.context.object; t.data.materials.append(hm); bpy.ops.object.shade_smooth()
    for v in t.data.vertices: a = math.atan2(v.co.y, v.co.x); u = v.co.xy.length-.058; k = 1+.12*math.sin(a*9+math.atan2(v.co.z, u)*1.0); v.co.x += math.cos(a)*u*(k-1); v.co.y += math.sin(a)*u*(k-1); v.co.z *= k
    P = [t]
    for k in range(230): a, b = q.uniform(0, 6.3), q.uniform(-.2, 3.4); r = .058+.0188*math.cos(b); o = kure(.0024, (r*math.cos(a), r*math.sin(a), .0188*math.sin(b)), (1.7, 1, .6), su, (0, 0, q.uniform(0, 3))); P.append(o)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in P]; bpy.context.view_layer.objects.active = t; bpy.ops.object.join(); t.hide_render = True
    for kat in range(3):
        for x in range(-4, 5):
            for y in range(-3, 4):
                if kat == 2 and q.random() < .35: continue
                c = kopya(t, (x*.118+(y % 2)*.059+q.gauss(0, .008)+kat*.04, y*.10+q.gauss(0, .008)+kat*.03, kat*.03), (q.gauss(0, .16), q.gauss(0, .16), q.uniform(0, 6)), q.uniform(.95, 1.08)); c.hide_render = False
    cek('simitler', (0, 0, 2), (0, 0, 0), (420, 300), .60)
IS = {**{f'yigin{i}': (lambda i=i: yigin(i)) for i in range(8)}, **dict(klima=klima, kasa=kasa, dal=dal, tost=tost, sucuk=sucuk, ayran=ayran, cay=cay, simitler=simitler)}
if __name__ == '__main__':
    for a in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []) or list(IS): IS[a](); print('TAMAM', a, flush=True)
