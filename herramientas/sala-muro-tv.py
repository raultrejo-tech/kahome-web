# Sala con muro de TV, camara frontal. Uso: blender -b -P sala.py -- capa ancho muestras salida
# El plano del muro (y=0) mide 6.1 x 3.05 m en la imagen; modulo = 6.1/30.
import bpy, sys, math, random
from mathutils import Vector
capa, ancho, muestras, salida = sys.argv[sys.argv.index("--")+1:]
ancho, muestras = int(ancho), int(muestras)
frente = capa == "frente"
led = capa.endswith("-luz")
tipo = capa.replace("-luz", "")
random.seed(4)
W, H, Z0 = 6.1, 3.05, -0.42
M = W/30
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat(n, color=(.8,.8,.8), rough=.5, metal=0, emi=None, fuerza=0):
    m = bpy.data.materials.new(n); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emi:
        b.inputs["Emission Color"].default_value = (*emi, 1); b.inputs["Emission Strength"].default_value = fuerza
    return m
class N:
    def __init__(s, m): s.t = m.node_tree; s.b = s.t.nodes["Principled BSDF"]
    def add(s, tipo, **k):
        n = s.t.nodes.new(tipo)
        for a, v in k.items():
            if a.startswith("in_"):
                key = a[3:]; n.inputs[int(key) if key.isdigit() else key.replace("_", " ")].default_value = v
            else: setattr(n, a, v)
        return n
    def l(s, a, b): s.t.links.new(a, b)
    def rampa(s, fac, pts):
        r = s.add("ShaderNodeValToRGB"); e = r.color_ramp.elements
        while len(e) < len(pts): e.new(.5)
        for i, (p, c) in enumerate(pts): e[i].position = p; e[i].color = (*c, 1)
        s.l(fac, r.inputs[0]); return r.outputs[0]
    def math(s, op, a, b=0.0, clamp=False):
        n = s.add("ShaderNodeMath", operation=op, use_clamp=clamp)
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: s.l(v, n.inputs[i])
        return n.outputs[0]
    def mix(s, f, a, b, modo="MIX"):
        n = s.add("ShaderNodeMixRGB", blend_type=modo)
        for i, v in enumerate((f, a, b)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            elif isinstance(v, tuple): n.inputs[i].default_value = (*v, 1)
            else: s.l(v, n.inputs[i])
        return n.outputs[0]
    def pos(s, escala, rot=(0,0,0), loc=(0,0,0)):
        g = s.add("ShaderNodeNewGeometry"); mp = s.add("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = escala; mp.inputs["Rotation"].default_value = rot; mp.inputs["Location"].default_value = loc
        s.l(g.outputs["Position"], mp.inputs[0]); return mp.outputs[0]
    def ruido(s, v, esc, det=8, dist=0, r=.55):
        n = s.add("ShaderNodeTexNoise", in_Scale=esc, in_Detail=det, in_Distortion=dist, in_Roughness=r)
        s.l(v, n.inputs["Vector"]); return n.outputs[0]

def caja(n, x0, x1, y0, y1, z0, z1, m, bisel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0+x1)/2, (y0+y1)/2, (z0+z1)/2))
    o = bpy.context.object; o.name = n; o.scale = (x1-x0, y1-y0, z1-z0)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bisel:
        b = o.modifiers.new("b", "BEVEL"); b.width = bisel; b.segments = 3
        bpy.ops.object.shade_smooth(); o.modifiers.new("w", "WEIGHTED_NORMAL")
    o.data.materials.append(m); return o
def torno(n, perfil, x, y, z, m):  # perfil [(radio, alto)]
    v, f, k = [], [], 64
    for r, h in perfil:
        for i in range(k): a = i*2*math.pi/k; v.append((r*math.cos(a), r*math.sin(a), h))
    for j in range(len(perfil)-1):
        for i in range(k): f.append((j*k+i, j*k+(i+1)%k, (j+1)*k+(i+1)%k, (j+1)*k+i))
    me = bpy.data.meshes.new(n); me.from_pydata(v, [], f); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(n, me); o.location = (x, y, z); sc.collection.objects.link(o); return o
def tubo(n, pts, r, m):
    c = bpy.data.curves.new(n, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 4
    s = c.splines.new("NURBS"); s.points.add(len(pts)-1); s.use_endpoint_u = True; s.order_u = 4
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    o = bpy.data.objects.new(n, c); c.materials.append(m); sc.collection.objects.link(o); return o
def luz(n, tipo_, loc, dire, energia, color, tam=(1, 1)):
    d = bpy.data.lights.new(n, tipo_); d.energy = energia; d.color = color
    if tipo_ == "AREA": d.shape = "RECTANGLE"; d.size, d.size_y = tam
    o = bpy.data.objects.new(n, d); o.location = loc
    o.rotation_euler = Vector(dire).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); return o

# ---------- materiales ----------
pared = mat("pared", (.60, .555, .49), .9)
n = N(pared); p = n.pos((1, 1, 1))
if tipo == "base":
    man = n.ruido(p, 1.3, 6); c = n.rampa(man, [(.35, (.44, .395, .325)), (.65, (.60, .56, .49))])
    hum = n.rampa(n.ruido(n.pos((1,1,.8), loc=(3,0,1)), .9, 9, .4, .62), [(.56,(0,0,0)),(.60,(.55,.55,.55)),(.63,(.22,.22,.22))])
    c = n.mix(hum, c, (.33,.27,.19))
    gr = n.math("POWER", (lambda q: n.math("SUBTRACT", 1.0, n.math("DIVIDE", n.math("ABSOLUTE", n.math("SUBTRACT", q, .5)), .006), True))(n.ruido(n.pos((1,1,.5), loc=(7,0,2)), .75, 12, .3, .6)), 1.0)
    c = n.mix(n.math("MULTIPLY", n.math("MULTIPLY", gr, .75), n.rampa(n.ruido(n.pos((1,1,1), loc=(1,0,5)), .8, 1), [(.55,(0,0,0)),(.62,(1,1,1))])), c, (.12,.10,.08))
    n.l(c, n.b.inputs["Base Color"])
bm = n.add("ShaderNodeBump", in_Strength=.22, in_Distance=.01); n.l(n.ruido(p, 60, 4), bm.inputs["Height"]); n.l(bm.outputs[0], n.b.inputs["Normal"])

marmol = mat("marmol", (.9, .9, .9), .09); n = N(marmol)
rot = (0, math.radians(38), 0)
p = n.pos((.62, 1, 1.25), rot, (3.1, 0, 1.7))
def veta(esc, dist, ancho_, det=7, off=0):
    q = n.pos((.55, 1, 1.5), rot, (off, off*2, off*.7))
    r = n.ruido(q, esc, det, dist, .52)
    d = n.math("ABSOLUTE", n.math("SUBTRACT", r, .5))
    return n.math("SUBTRACT", 1.0, n.math("DIVIDE", d, ancho_), True)
nube = n.ruido(p, 1.1, 8, .6)
base = n.rampa(nube, [(.3, (.73, .73, .735)), (.52, (.87, .865, .85)), (.75, (.90, .895, .88))])
g = n.math("MULTIPLY", n.math("POWER", veta(.62, .55, .075, 10, 2.3), 1.5), n.rampa(n.ruido(p, 1.7, 3), [(.36, (0, 0, 0)), (.52, (1, 1, 1))]))
donde = n.rampa(n.ruido(p, 1.7, 3), [(.36, (0, 0, 0)), (.52, (1, 1, 1))])
grano = n.rampa(n.ruido(p, 9, 10, .4, .7), [(.35, (.25, .25, .25)), (.62, (1, 1, 1))])
c = n.mix(n.math("MULTIPLY", n.math("MULTIPLY", g, grano), .5), base, (.22, .225, .24))
nucleo = n.math("MULTIPLY", n.math("POWER", veta(.62, .55, .016, 12, 2.3), .8), donde)
c = n.mix(n.math("MULTIPLY", n.math("MULTIPLY", nucleo, grano), .95), c, (.06, .062, .075))
h = n.math("MULTIPLY", n.math("POWER", veta(1.7, 1.1, .018, 9, 7.1), 1.5), .55)
c = n.mix(h, c, (.16, .155, .16))
o_ = n.math("MULTIPLY", n.math("POWER", veta(1.0, 1.0, .02, 8, 12.4), 1.6), n.rampa(n.ruido(p, 2.1, 2), [(.42, (0, 0, 0)), (.6, (1, 1, 1))]))
c = n.mix(n.math("MULTIPLY", o_, .8), c, (.46, .27, .12))
n.l(c, n.b.inputs["Base Color"])

def madera(nombre, osc, med, cla, rough=.45, eje="z", var=.5):
    m = mat(nombre, med, rough); n = N(m)
    inf = n.add("ShaderNodeObjectInfo"); g = n.add("ShaderNodeNewGeometry")
    cx = n.add("ShaderNodeCombineXYZ"); n.l(n.math("MULTIPLY", inf.outputs["Random"], 40), cx.inputs[0]); n.l(n.math("MULTIPLY", inf.outputs["Random"], 23), cx.inputs[2])
    ad = n.add("ShaderNodeVectorMath", operation="ADD"); n.l(g.outputs["Position"], ad.inputs[0]); n.l(cx.outputs[0], ad.inputs[1])
    mp = n.add("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (22, 22, 1.1) if eje == "z" else (1.1, 22, 22)
    n.l(ad.outputs[0], mp.inputs[0])
    r = n.ruido(mp.outputs[0], 1.6, 9, .5, .6)
    c = n.rampa(r, [(.28, osc), (.5, med), (.72, cla)])
    hs = n.add("ShaderNodeHueSaturation"); n.l(c, hs.inputs["Color"]); n.l(n.math("ADD", n.math("MULTIPLY", inf.outputs["Random"], var), 1-var/2), hs.inputs["Value"])
    n.l(hs.outputs[0], n.b.inputs["Base Color"])
    b = n.add("ShaderNodeBump", in_Strength=.12, in_Distance=.003); n.l(r, b.inputs["Height"]); n.l(b.outputs[0], n.b.inputs["Normal"])
    return m
nogal = madera("nogal", (.075, .030, .013), (.20, .088, .038), (.34, .165, .075))
roble = madera("roble", (.20, .125, .07), (.33, .22, .13), (.43, .30, .185), .5, "x", .12)
negro = mat("negro", (.012, .011, .010), .6)
marco = mat("marco", (.01, .01, .011), .3, .6)
pantalla = mat("pantalla", (.006, .007, .009), .13)
crema = mat("crema", (.62, .57, .49), .55)
barro = mat("barro", (.36, .16, .085), .8)
ceram = mat("ceramica", (.72, .68, .60), .65)
petro = mat("petroleo", (.03, .085, .115), .85)
hoja = mat("hoja", (.045, .12, .055), .45)
tallo = mat("tallo", (.14, .09, .05), .8)
paja = mat("paja", (.58, .43, .26), .95)
laton = mat("laton", (.65, .43, .18), .28, 1)
tela = mat("tela", (.55, .47, .36), .95)
n = N(tela); b = n.add("ShaderNodeBump", in_Strength=.5, in_Distance=.004); n.l(n.ruido(n.pos((1,1,1)), 220, 2), b.inputs["Height"]); n.l(b.outputs[0], n.b.inputs["Normal"])
piso = mat("piso", (.55, .5, .43), .22); n = N(piso)
br = n.add("ShaderNodeTexBrick", offset=0, in_Scale=1, in_Mortar_Size=.004, in_Brick_Width=.9, in_Row_Height=.9)
n.l(n.pos((1,1,1), loc=(.45, .2, 0)), br.inputs["Vector"])
br.inputs["Color1"].default_value = (.58,.535,.465,1); br.inputs["Color2"].default_value = (.54,.495,.43,1); br.inputs["Mortar"].default_value = (.3,.27,.23,1)
n.l(n.mix(.35, br.outputs[0], n.rampa(n.ruido(n.pos((1,1,1)), 2.5, 8, 1), [(.3, (.42,.385,.33)), (.7, (.66,.62,.55))])), n.b.inputs["Base Color"])
led_m = mat("led", (1,1,1), .5, 0, (1, .62, .28), 75 if led else 0)

# ---------- cuarto ----------
fondo, delante = [], []
fondo += [caja("muro", -5, 5, 0, .1, -.05, 2.95, pared), caja("piso", -5, 5, -8, .1, -.1, 0, piso),
          caja("techo", -5, 5, -8, .1, 2.86, 2.95, mat("techo", (.8,.78,.74), .9))]
if tipo in ("base",): fondo.append(caja("zoclo", -5, 5, -.012, 0, 0, .09, mat("zoc", (.5,.46,.4), .6)))

TX, TZ0, TZ1 = .96, .80, 1.88     # television 85"
prof = 0.0
if tipo in ("lambrin", "dos"):
    prof = .035
    for i in range(-6, 156):
        x = -W/2 + i*M/5
        if tipo == "dos" and x > -6*M-.001 and x < 6*M-.001: continue
        fondo.append(caja("duela", x+M*.027, x+M*.173, -.034, -.006, 0, 2.86, nogal, .004))
    fondo.append(caja("respaldo", -4, 4, -.007, 0, 0, 2.86, negro))
if tipo in ("placa", "dos"):
    k = 9 if tipo == "placa" else 6
    prof = .075
    for i in range(k//3 if tipo == "placa" else 2):
        w = 6*M; x = -k*M + i*w
        fondo.append(caja("placa", x+.0008, x+w-.0008, -prof, -prof+.02, 0, 2.86, marmol, .0012))
    # tira de luz en la orilla de la placa, detras
    for s in (-1, 1): fondo.append(caja("led", s*(k*M-.05)-.008, s*(k*M-.05)+.008, -.052, -.044, .02, 2.84, led_m))
if tipo == "base":  # cables colgando y contacto
    cab = mat("cable", (.02,.02,.02), .5)
    fondo += [tubo("c1", [(-.12,-.02,.95),(-.14,-.02,.8),(-.24,-.03,.68),(-.10,-.03,.58),(-.18,-.03,.45)], .007, cab),
              tubo("c2", [(.05,-.02,.95),(.06,-.02,.78),(.16,-.03,.66),(.10,-.03,.45)], .006, cab),
              tubo("c3", [(.09,-.02,.95),(.12,-.02,.76),(.02,-.03,.63),(.30,-.02,.62),(.42,-.012,.66)], .005, mat("cable2",(.75,.73,.7),.5)),
              caja("contacto", .38, .50, -.012, 0, .62, .70, mat("cont",(.82,.80,.75),.4), .004)]
# halo detras de la television
for s in (-1, 1): fondo.append(caja("ledtv", s*(TX-.10)-.008, s*(TX-.10)+.008, -prof-.022, -prof-.014, TZ0+.1, TZ1-.1, led_m))
for z in (TZ0+.1, TZ1-.1): fondo.append(caja("ledtv", -TX+.1, TX-.1, -prof-.022, -prof-.014, z-.008, z+.008, led_m))

T = -.13   # frente de la tele: igual en todas las capas
delante += [caja("tv", -TX, TX, T, T+.03, TZ0, TZ1, marco, .004), caja("pant", -TX+.009, TX-.009, T-.0015, T, TZ0+.012, TZ1-.009, pantalla)]
MX, MY = 1.83, -.52  # mueble flotado
delante += [caja("cubierta", -MX, MX, MY, -.08, .47, .50, roble, .003), caja("cuerpo", -MX+.01, MX-.01, MY+.02, -.08, .17, .468, crema)]
for i in range(4):
    a = (2*MX-.02)/4; delante.append(caja("cajon", -MX+.01+i*a+.002, -MX+.01+(i+1)*a-.002, MY, MY+.02, .172, .455, crema, .002))
fondo.append(caja("ledmueble", -MX+.1, MX-.1, -.2, -.19, .155, .165, led_m))
# adornos
delante += [torno("jarron", [(0,0),(.055,0),(.085,.06),(.095,.13),(.07,.21),(.035,.26),(.04,.285),(.032,.283),(.028,.25)], 1.36, -.33, .50, barro),
            torno("jarron2", [(0,0),(.05,0),(.062,.03),(.062,.10),(.045,.13),(.04,.128),(.05,.09)], 1.60, -.36, .50, ceram)]
for i in range(15):
    a = random.uniform(0, 6.28); r = random.uniform(.05, .22); h = random.uniform(.42, .66); x0, y0, z0 = 1.36, -.33, .74
    pts = [(x0,y0,z0),(x0+r*.2*math.cos(a),y0+r*.15*math.sin(a),z0+h*.4),(x0+r*.6*math.cos(a),y0+r*.35*math.sin(a),z0+h*.8),(x0+r*1.1*math.cos(a),y0+r*.5*math.sin(a),z0+h)]
    delante.append(tubo("t", pts, .0018, paja))
    q0, q1 = Vector(pts[2]), Vector(pts[3])
    for j in range(46):
        f = j/45; c = q0.lerp(q1, f*1.15); L = .05*(1-f*.7)
        d = Vector((random.gauss(0,1), random.gauss(0,1), 1.4)).normalized()*L
        delante.append(tubo("p", [tuple(c), tuple(c+d*.5), tuple(c+d*.8+Vector((0,0,-.004))), tuple(c+d+Vector((0,0,-.012)))], .0016, paja))
z = .50
for w, h, col in ((.30,.035,(.55,.50,.42)), (.26,.028,(.05,.12,.15)), (.22,.03,(.62,.33,.16))):
    delante.append(caja("libro", -1.44-w/2, -1.44+w/2, -.42, -.24, z, z+h, mat("l", col, .7), .003)); z += h
delante.append(torno("cuenco", [(0,0),(.03,0),(.065,.03),(.08,.06),(.076,.06),(.06,.034),(0,.012)], -1.44, -.33, z, laton))
# planta de piso a la izquierda
PX, PY = -2.42, -.62
delante.append(torno("maceta", [(0,0),(.15,0),(.19,.20),(.20,.38),(.185,.38),(.175,.33),(0,.33)], PX, PY, 0, ceram))
def hoja_mesh():
    v, f = [], []; k = 8
    for i in range(k+1):
        t = i/k; w = .5*math.sin(math.pi*t**.8)*.62; z_ = .18*math.sin(math.pi*t)-.25*t*t
        v += [(t, -w, z_+.10*w*2), (t, 0, z_), (t, w, z_+.10*w*2)]
    for i in range(k):
        for j in (0, 1): a = i*3+j; f.append((a, a+3, a+4, a+1))
    me = bpy.data.meshes.new("hoja"); me.from_pydata(v, [], f); me.materials.append(hoja)
    for q in me.polygons: q.use_smooth = True
    return me
hm = hoja_mesh()
for k in range(7):
    a = k*2.4; r = .10+.24*random.random(); h = .85+.85*random.random()
    P = [Vector((PX+.04*math.cos(a), PY+.04*math.sin(a), .33)), Vector((PX+.3*r*math.cos(a), PY+.2*r*math.sin(a), .33+h*.5)), Vector((PX+r*math.cos(a), PY+.6*r*math.sin(a), .33+h))]
    delante.append(tubo("tallo", [tuple(P[0]), tuple(P[0].lerp(P[1],.6)), tuple(P[1]), tuple(P[2])], .007, tallo))
    for j in range(11):
        f = .28+.72*j/10; c = P[0].lerp(P[1], f*2) if f < .5 else P[1].lerp(P[2], f*2-1)
        o = bpy.data.objects.new("h", hm); o.location = c; s = random.uniform(.17, .27); o.scale = (s, s*.8, s)
        o.rotation_euler = (random.uniform(-.4,.4), random.uniform(-.75,.1), j*2.4+random.uniform(-.4,.4)); sc.collection.objects.link(o); delante.append(o)
# puf y tapete
fondo.append(caja("tapete", -2.0, 2.0, -3.4, -1.0, 0, .015, tela, .006))
delante.append(torno("puf", [(0,0),(.27,0),(.31,.03),(.325,.12),(.325,.28),(.30,.36),(.24,.39),(0,.395)], 2.38, -.95, 0, petro))
delante.append(torno("aro", [(.315,.055),(.332,.055),(.332,.075),(.315,.075)], 2.38, -.95, 0, laton))

# ---------- luz ----------
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.75,.82,.92,1); sc.world.node_tree.nodes["Background"].inputs[1].default_value = .10
k = .5 if led else 1
luz("ventana", "AREA", (-4.3, -2.3, 1.6), (1, .42, -.08), 190*k*(1.15), (1, .86, .68), (2.2, 2.3))
rel = luz("relleno", "AREA", (1.5, -6.5, 2.4), (-.1, 1, -.25), 95*k, (.95, .95, 1), (4, 2))
rel.visible_glossy = False
s = luz("spots", "AREA", (0, -.75, 2.80), (0, .30, -1), 26*k, (1, .82, .6), (5.4, .06))

# ---------- capas ----------
if capa in ("placa", "lambrin", "dos"):  # las piezas se mueven: no deben traer pegada la sombra de la tele
    for o in delante[:2] + [o for o in fondo if o.name.startswith("ledtv")]: o.hide_render = True
if frente:
    for o in fondo: o.visible_camera = False
    sc.render.film_transparent = True
else:
    for o in delante: o.visible_camera = False

cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
D = 6.6; co.location = (0, -D, 1.25); co.rotation_euler = (math.pi/2, 0, 0)
cam.sensor_width = 36; cam.lens = 36*D/W; cam.shift_y = (Z0+H/2-1.25)/W
r = sc.render; r.engine = "CYCLES"; r.resolution_x = ancho; r.resolution_y = ancho//2; r.resolution_percentage = 100
try:
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "ONEAPI"; pr.get_devices()
    ds = [d for d in pr.devices if d.type == "ONEAPI"]
    for d in pr.devices: d.use = d.type == "ONEAPI"
    if ds: sc.cycles.device = "GPU"
    print("GPU", [d.name for d in ds])
except Exception as e: print("CPU", e)
sc.cycles.samples = muestras; sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"; sc.cycles.max_bounces = 8
sc.cycles.sample_clamp_indirect = 4
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .55
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA" if frente else "RGB"
r.filepath = salida; bpy.ops.render.render(write_still=True)
