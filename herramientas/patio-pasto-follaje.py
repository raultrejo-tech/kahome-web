# Patio con pasto y follaje artificial, camara frontal (misma idea que sala-muro-tv.py).
# Uso: blender -b --python-exit-code 1 -P patio-pasto-follaje.py -- capa ancho muestras salida.png
# Capas: base (patio de cemento, de tarde), dos (con pasto y follaje: de aqui se recortan las piezas),
#        frente (sillas, mesa, macetas y focos, fondo transparente; en base y dos solo se ve su sombra),
#        dos-luz, pasto-luz, follaje-luz (terminado, completo y de noche),
#        rollo (rollo de pasto, fondo transparente), pasto-ficha y follaje-ficha (acercamientos).
# En el plano del muro (y=0) la imagen mide 6 x 3 m; cada panel de follaje mide .5 m y cada rollo de pasto 2 m.
# El piso empieza al 63.33 % de alto y el punto de fuga queda en x=50 %, y=6.67 % (gesto.js usa estos numeros).
import bpy, sys, math, random
from mathutils import Vector, Matrix, Euler
capa, ancho, muestras, salida = sys.argv[sys.argv.index("--")+1:]
ancho, muestras = int(ancho), int(muestras)
noche = capa.endswith("-luz"); ficha = capa.endswith("-ficha"); rollo = capa == "rollo"; frente = capa == "frente"
tipo = capa.replace("-luz", "").replace("-ficha", "")
con_pasto = tipo in ("dos", "pasto"); con_follaje = tipo in ("dos", "follaje")
W, H, Z0, CZ, D = 6.0, 3.0, -1.1, 1.7, 6.6
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ---------- ayudas ----------
def mat(n, color=(.8,.8,.8), rough=.5, metal=0, emi=None, fuerza=0):
    m = bpy.data.materials.new(n); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emi: b.inputs["Emission Color"].default_value = (*emi, 1); b.inputs["Emission Strength"].default_value = fuerza
    return m
class N:
    def __init__(s, m): s.t = m.node_tree; s.b = s.t.nodes["Principled BSDF"]
    def add(s, t, **k):
        n = s.t.nodes.new(t)
        for a, v in k.items():
            if a.startswith("in_"): n.inputs[a[3:].replace("_", " ")].default_value = v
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
    def ruido(s, esc, det=8, dist=0, r=.55, escala=(1,1,1), loc=(0,0,0)):
        g = s.add("ShaderNodeNewGeometry"); mp = s.add("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = escala; mp.inputs["Location"].default_value = loc
        s.l(g.outputs["Position"], mp.inputs[0])
        n = s.add("ShaderNodeTexNoise", in_Scale=esc, in_Detail=det, in_Distortion=dist, in_Roughness=r)
        s.l(mp.outputs[0], n.inputs["Vector"]); return n.outputs[0]
    def linea(s, r, grueso):  # raya fina donde el ruido cruza .5: grietas
        return s.math("SUBTRACT", 1.0, s.math("DIVIDE", s.math("ABSOLUTE", s.math("SUBTRACT", r, .5)), grueso), True)
    def relieve(s, h, fuerza, dist):
        b = s.add("ShaderNodeBump", in_Strength=fuerza, in_Distance=dist); s.l(h, b.inputs["Height"]); s.l(b.outputs[0], s.b.inputs["Normal"])

def malla(n, v, f, m, col=None, liso=False):
    me = bpy.data.meshes.new(n); me.from_pydata(v, [], f); me.materials.append(m)
    if col:
        a = me.color_attributes.new("tono", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", [c for t in col for c in (t[0], t[1], 0, 1)])
    if liso: me.polygons.foreach_set("use_smooth", [True]*len(me.polygons))
    return me
def pon(n, me, loc=(0,0,0), rot=(0,0,0), esc=1):
    o = bpy.data.objects.new(n, me); o.location = loc; o.rotation_euler = rot
    o.scale = esc if isinstance(esc, tuple) else (esc,)*3
    sc.collection.objects.link(o); return o
def caja(n, x0, x1, y0, y1, z0, z1, m, bisel=0.0):
    v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    o = pon(n, malla(n, v, [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)], m))
    if bisel: b = o.modifiers.new("b", "BEVEL"); b.width = bisel; b.segments = 3
    return o
def torno(n, perfil, loc, m):
    v, f, k = [], [], 64
    for r, h in perfil:
        for i in range(k): a = i*2*math.pi/k; v.append((r*math.cos(a), r*math.sin(a), h))
    for j in range(len(perfil)-1):
        for i in range(k): f.append((j*k+i, j*k+(i+1)%k, (j+1)*k+(i+1)%k, (j+1)*k+i))
    return pon(n, malla(n, v, f, m, liso=True), loc)
def tubo(n, pts, r, m, cerrado=False, tipo_="NURBS"):
    c = bpy.data.curves.new(n, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 3
    s = c.splines.new(tipo_); s.points.add(len(pts)-1); s.use_cyclic_u = cerrado
    if tipo_ == "NURBS": s.use_endpoint_u = not cerrado; s.order_u = min(4, len(pts))
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    c.materials.append(m); o = bpy.data.objects.new(n, c); sc.collection.objects.link(o); return o
def luz(n, t, loc, dire, energia, color, tam=None, **k):
    d = bpy.data.lights.new(n, t); d.energy = energia; d.color = color
    if t == "AREA": d.shape = "RECTANGLE"; d.size, d.size_y = tam
    for a, v in k.items(): setattr(d, a, v)
    o = bpy.data.objects.new(n, d); o.location = loc
    o.rotation_euler = Vector(dire).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); return o

# ---------- materiales ----------
muro = mat("muro", (.4,.17,.09), .92); n = N(muro)      # aplanado de cal, color barro, asoleado
c = n.rampa(n.ruido(1.1, 7, .3), [(.3, (.17,.055,.030)), (.52, (.25,.088,.046)), (.75, (.33,.135,.075))])
c = n.mix(n.rampa(n.ruido(.9, 9, .4, .62, (1,1,.7), (3,0,1)), [(.57,(0,0,0)), (.63,(.5,.5,.5))]), c, (.36,.20,.13))
c = n.mix(n.math("MULTIPLY", n.linea(n.ruido(.7, 12, .3, .6, (1,1,.5), (7,0,2)), .0025), .4), c, (.10,.04,.025))
g = n.add("ShaderNodeNewGeometry"); sx = n.add("ShaderNodeSeparateXYZ"); n.l(g.outputs["Position"], sx.inputs[0])
pie = n.math("MULTIPLY", n.math("SUBTRACT", 1.0, n.math("DIVIDE", sx.outputs[2], .38), True), n.ruido(2.2, 8, .5))  # salitre abajo
c = n.mix(n.math("MULTIPLY", pie, 1.1, True), c, (.36,.27,.21))
blk = n.add("ShaderNodeTexBrick", in_Scale=1, in_Mortar_Size=.009, in_Mortar_Smooth=.4, in_Brick_Width=.40, in_Row_Height=.20)
eje = n.add("ShaderNodeCombineXYZ"); n.l(sx.outputs[0], eje.inputs[0]); n.l(sx.outputs[2], eje.inputs[1]); n.l(eje.outputs[0], blk.inputs["Vector"])
blk.inputs["Color1"].default_value = (.30,.27,.235,1); blk.inputs["Color2"].default_value = (.23,.205,.18,1); blk.inputs["Mortar"].default_value = (.12,.105,.09,1)
caido = n.rampa(n.ruido(1.15, 9, .3, .6, (.8,1,1), (6.3,0,4.1)), [(.585,(0,0,0)), (.60,(1,1,1))])  # aqui se cayo el aplanado
c = n.mix(n.math("MULTIPLY", blk.outputs["Fac"], .45), c, (.12,.045,.026))   # las juntas se marcan en todo el muro
n.l(n.mix(caido, c, blk.outputs["Color"]), n.b.inputs["Base Color"])
n.relieve(n.math("SUBTRACT", n.math("SUBTRACT", n.ruido(26, 8, .2), n.math("MULTIPLY", blk.outputs["Fac"], 1.2)), n.math("MULTIPLY", caido, 1.5)), .5, .012)

cemento = mat("cemento", (.4,.38,.35), .85); n = N(cemento)
c = n.rampa(n.ruido(1.6, 10, .5, .62), [(.3, (.13,.12,.105)), (.5, (.24,.225,.20)), (.72, (.34,.32,.29))])
c = n.mix(n.rampa(n.ruido(.8, 6, .6, .6, (1,1,1), (5,2,0)), [(.55,(0,0,0)), (.66,(.6,.6,.6))]), c, (.13,.115,.095))
donde = n.rampa(n.ruido(.7, 2, 0, .5, (1,1,1), (4,4,0)), [(.50,(0,0,0)), (.56,(1,1,1))])
gr = n.math("MULTIPLY", n.linea(n.ruido(.42, 9, .2, .5, (1,1,1), (2,9,0)), .0035), donde)
losa = n.add("ShaderNodeTexBrick", offset=0, in_Scale=1, in_Mortar_Size=.009, in_Brick_Width=1.5, in_Row_Height=1.25)
g = n.add("ShaderNodeNewGeometry"); n.l(g.outputs["Position"], losa.inputs["Vector"])  # juntas del colado
gr = n.math("MAXIMUM", gr, losa.outputs["Fac"])
c = n.mix(n.math("MULTIPLY", gr, .9), c, (.035,.03,.025)); n.l(c, n.b.inputs["Base Color"])
n.relieve(n.math("SUBTRACT", n.ruido(30, 6), n.math("MULTIPLY", gr, 3.0)), .45, .01)

def verde(nombre, oscuro, medio, claro, rough, pasa):  # "tono": r = azar de la hoja, g = de la base a la punta
    m = mat(nombre, medio, rough); n = N(m)
    a = n.add("ShaderNodeAttribute", attribute_name="tono"); s = n.add("ShaderNodeSeparateColor"); n.l(a.outputs["Color"], s.inputs[0])
    c = n.rampa(s.outputs[0], [(.05, oscuro), (.5, medio), (.97, claro)])
    c = n.mix(1.0, c, n.rampa(s.outputs[1], [(0, (.35,.35,.35)), (.7, (1,1,1))]), "MULTIPLY")
    n.l(c, n.b.inputs["Base Color"]); n.b.inputs["Specular IOR Level"].default_value = .35
    t = n.add("ShaderNodeBsdfTranslucent"); n.l(n.mix(1.0, c, (1.0,1.15,.5), "MULTIPLY"), t.inputs[0])
    mx = n.add("ShaderNodeMixShader"); mx.inputs[0].default_value = pasa
    n.l(n.b.outputs[0], mx.inputs[1]); n.l(t.outputs[0], mx.inputs[2]); n.l(mx.outputs[0], n.t.nodes["Material Output"].inputs[0]); return m
m_pasto = verde("pasto", (.05,.15,.025), (.10,.27,.045), (.23,.42,.10), .5, .4)
m_paja = verde("paja", (.20,.17,.06), (.28,.23,.09), (.36,.31,.14), .7, .1)
m_hoja = verde("hoja", (.012,.055,.014), (.030,.115,.022), (.105,.23,.035), .32, .22)
m_ancha = verde("ancha", (.02,.10,.03), (.05,.19,.05), (.13,.31,.06), .35, .25)
m_fondo = mat("fondo", (.010,.022,.008), .95)
negro = mat("negro", (.012,.012,.012), .4, .5); respaldo = mat("respaldo", (.018,.020,.018), .8)
barro = mat("barro", (.40,.17,.085), .8); cuerda = mat("cuerda", (.80,.43,.045), .38)
madera = mat("madera", (.30,.17,.085), .5); vidrio = mat("vidrio", (.75,.88,.86), .05); vidrio.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = .9
crema = mat("crema", (.66,.60,.50), .7)
foco_m = mat("foco", (1,.8,.5), .3, 0, (1,.50,.16), 9 if noche else 2.5)

# ---------- pasto: parches de .3 m que se repiten ----------
def parche_pasto(k, lado=.30, hojas=2100):
    v, f, col = [], [], []
    for _ in range(hojas):
        x, y = random.uniform(-lado/2, lado/2), random.uniform(-lado/2, lado/2)
        a = random.uniform(0, 6.283); L = random.uniform(.024, .038); w = random.uniform(.0011, .0018)
        dx, dy = math.cos(a), math.sin(a); cae = random.uniform(.15, .75)*L; t = random.random(); b = len(v)
        ly = -.25*L  # todas peinadas un poco hacia el frente
        for q, an in ((0, 1), (.55, .9)):
            cx, cy = x+dx*cae*q*q, y+dy*cae*q*q+ly*q*q; z = L*q*(1-.25*q*cae/L)
            v += [(cx-dy*w*an, cy+dx*w*an, z), (cx+dy*w*an, cy-dx*w*an, z)]; col += [(t, q)]*2
        v.append((x+dx*cae, y+dy*cae+ly, L*(1-.25*cae/L))); col.append((t, 1))
        f += [(b, b+1, b+3, b+2), (b+2, b+3, b+4)]
    return malla(f"pasto{k}", v, f, m_pasto, col)
def parche_paja(lado=.30, n_=130):  # fibra rizada color paja, entre las hojas
    v, f, col = [], [], []
    for _ in range(n_):
        p = Vector((random.uniform(-lado/2, lado/2), random.uniform(-lado/2, lado/2), .004)); a = random.uniform(0, 6.283); t = random.random(); b = len(v)
        for q in range(5):
            v += [tuple(p), tuple(p+Vector((0, 0, .0016)))]; col += [(t, .8)]*2
            a += random.uniform(-1.1, 1.1); p = p+Vector((math.cos(a)*.007, math.sin(a)*.007, random.uniform(-.003, .006)))
        f += [(b+2*q, b+2*q+2, b+2*q+3, b+2*q+1) for q in range(4)]
    return malla("paja", v, f, m_paja, col)
def pasto(x0, x1, y0, y1, z=.012):
    ps, pj, L = [parche_pasto(i) for i in range(4)], parche_paja(), .30
    caja("tapete", x0, x1, y0, y1, 0, z, m_fondo)
    for i in range(math.ceil((x1-x0)/L)):
        for j in range(math.ceil((y1-y0)/L)):
            c = (x0+(i+.5)*L, y1-(j+.5)*L, z)
            if c[1]-L/2 < y0-.001: continue
            pon("p", random.choice(ps), c, (0, 0, 0), (random.choice((-1, 1)), 1, random.uniform(.93, 1.07)))
            pon("j", pj, c, (0, 0, random.randrange(4)*math.pi/2))

# ---------- follaje: paneles de .5 m ----------
def hoja(v, f, col, p, dire, nor, L, w, t, luz_):  # hoja con doblez al centro
    s = dire.cross(nor).normalized(); b = len(v)
    for q, an, sube in ((0, .12, 0), (.35, 1, .10), (.7, .75, .10), (1, .05, -.06)):
        c = p+dire*L*q+nor*L*sube
        for lado in (-1, 0, 1): v.append(tuple(c+s*w*an*lado+nor*w*.35*an*abs(lado))); col.append((t, luz_))
    for q in range(3):
        for k in (0, 1): a = b+q*3+k; f.append((a, a+1, a+4, a+3))
def panel(k, mixto):
    v, f, col = [], [], []; M = .5
    for _ in range(620):  # ramitas de boj
        x, z = random.uniform(0, M), random.uniform(0, M); fondo = random.random()**.7
        y = -.012-.058*fondo; t0 = random.random()
        for _ in range(random.randint(4, 6)):
            d = Vector((random.gauss(0, 1), random.uniform(-1.1, .15), random.gauss(.25, 1))).normalized()
            nor = Vector((random.gauss(0, .55), -1, random.gauss(.45, .5))); nor = (nor-d*nor.dot(d)).normalized()
            L = random.uniform(.020, .034); t = min(1, max(0, .15+.55*t0*fondo+random.uniform(0, .3)))
            hoja(v, f, col, Vector((x, y, z)), d, nor, L, L*.27, t, .25+.75*fondo)
    me = malla(f"boj{k}", v, f, m_hoja, col, True); extra = None
    if mixto:
        v, f, col = [], [], []
        for _ in range(random.randint(2, 5)):  # helecho: tallo arqueado con hojitas a los lados
            p0 = Vector((random.uniform(.08, .42), -.05, random.uniform(.04, .46))); a = random.uniform(-.2, 6.4)
            d = Vector((math.cos(a), 0, math.sin(a)*.8+.2)).normalized(); LL = random.uniform(.13, .20); t0 = random.uniform(.35, .9)
            for i in range(17):
                q = i/16; c = p0+d*LL*q+Vector((0, -.055*math.sin(q*2.2), -.05*q*q)); an = (.052*math.sin(math.pi*min(1, q*.86+.12))+.006)
                lat = Vector((-d.z, 0, d.x))
                for s in (-1, 1): hoja(v, f, col, c, (lat*s+d*.45+Vector((0, -.12, -.1))).normalized(), Vector((0, -1, .3)).normalized(), an, .0052, t0, .55+.45*q)
        for _ in range(random.randint(1, 3)):  # roseta de hojas anchas
            p0 = Vector((random.uniform(.08, .42), -.055, random.uniform(.05, .45))); t0 = random.uniform(.4, 1)
            for i in range(9):
                a = i*2.4; d = Vector((math.cos(a), -.5-.05*i, math.sin(a))).normalized(); nor = Vector((-.4*math.cos(a), -1, -.4*math.sin(a)+.2)); nor = (nor-d*nor.dot(d)).normalized()
                hoja(v, f, col, p0, d, nor, random.uniform(.05, .075), .016, t0, .95)
        extra = malla(f"mixto{k}", v, f, m_ancha, col, True)
    return me, extra
def follaje(cols, filas):
    random.seed(21)  # mismas hojas en todas las capas, haya o no pasto
    ps = [panel(k, k > 1) for k in range(7)]
    caja("malla", cols[0]*.5, cols[1]*.5, -.012, 0, 0, filas*.5, m_fondo); antes = -1
    for j in range(filas):
        for i in range(*cols):
            k = random.choice([q for q in range(7) if q != antes]); antes = k; e = random.choice((-1, 1))
            for me in ps[k]:
                if me: pon("f", me, (i*.5+(0 if e > 0 else .5), 0, j*.5), (0, 0, 0), (e, 1, 1))

# ---------- rollo ----------
if rollo:
    k, L, R = 72, 2.0, .15; v, f = [], []
    for x in (-L/2, L/2):
        for i in range(k): a = i*2*math.pi/k; v.append((x, R*math.cos(a), R*math.sin(a)))
    f = [(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)]
    n = N(respaldo); n.l(n.rampa(n.ruido(14, 6, .3), [(.3, (.020,.024,.020)), (.7, (.055,.062,.052))]), n.b.inputs["Base Color"])
    n.relieve(n.ruido(160, 3, 0, .5, (.25,1,1)), .6, .004)
    pon("rollo", malla("r", v, f, respaldo, liso=True), (0, 0, R))
    ps = parche_pasto(9, .06, 330)
    for s in (-1, 1):  # el pasto asoma por las dos orillas
        for i in range(40): a = i*2*math.pi/40; pon("o", ps, (s*(L/2-.012), (R-.012)*math.cos(a), R+(R-.012)*math.sin(a)), (0, s*math.pi/2, 0), (.6, .6, .8))
    for i in range(33): pon("b", ps, (-L/2+.03+i*.06, -R*.62, .004), (.9, 0, 0), (1, 1, .9))   # y por el labio que toca el piso
else:
    caja("piso", -7, 7, -9, .1, -.1, 0, cemento); caja("muro", -7, 7, 0, .15, -.1, 3.0, muro)
    if con_pasto: pasto(*((-3.3, 3.3, -3.0, 0) if not ficha else (-1.5, 1.5, -2.1, 0)))
    if con_follaje: follaje((-7, 7), 5 if not ficha else 4)

# ---------- muebles: siempre estan; las patas quedan entre el pasto ----------
piso_z, fondo = 0, list(sc.objects)
def silla(x, y, giro):  # silla Acapulco
    M4 = Matrix.Translation((x, y, piso_z)) @ Matrix.Rotation(giro, 4, "Z"); P = lambda *q: tuple(M4 @ Vector(q))
    aro, centro, k = [], [], 64
    for i in range(k):
        a = i*2*math.pi/k; s, c = math.sin(a), math.cos(a)  # s=1 arriba y atras, s=-1 al frente
        an = .385*(1-.10*s); aro.append(P(an*c, .06+.33*s, .64+.30*s+.03*s*s)); centro.append(P(.075*c, .10+.06*s, .315+.045*s))
    tubo("aro", aro, .011, negro, True); tubo("aro2", centro, .007, negro, True)
    for i in range(k): tubo("cuerda", [aro[i], centro[i]], .0042, cuerda, tipo_="POLY")
    for s in (-1, 1):
        tubo("pata", [P(s*.36, .02, .60), P(s*.34, .0, .40), P(s*.24, -.22, .12), P(s*.27, -.27, 0)], .010, negro)
        tubo("pata", [P(s*.34, .16, .74), P(s*.28, .14, .40), P(s*.20, .24, .15), P(s*.23, .30, 0)], .010, negro)
    tubo("trav", [P(-.24, -.22, .12), P(0, -.20, .13), P(.24, -.22, .12)], .009, negro); tubo("trav", [P(-.20, .24, .15), P(0, .22, .16), P(.20, .24, .15)], .009, negro)
def agave(x, y, r):
    torno("maceta", [(0,0),(.13,0),(.17,.16),(.20,.33),(.215,.34),(.215,.38),(.19,.38),(.18,.33),(0,.33)], (x, y, piso_z), barro)
    v, f, col = [], [], []
    for i in range(34):
        a = i*2.39996; el = .15+1.25*(i/34); L = r*(1-.35*i/34)*random.uniform(.9, 1.1); t = random.uniform(.2, .8); b = len(v)
        d = Vector((math.cos(a)*math.cos(el), math.sin(a)*math.cos(el), math.sin(el))); s = Vector((-math.sin(a), math.cos(a), 0)); u = s.cross(d)*-1
        for q in range(9):
            q /= 8; w = .034*(math.sin(math.pi*min(1, .22+q*.78))**.8)*(1-q*.35)+.001; c = d*L*q+Vector((0, 0, .34-.05*q*q))
            v += [tuple(c-s*w+u*w*.5), tuple(c), tuple(c+s*w+u*w*.5)]; col += [(t, .5+.5*q)]*3
        for q in range(8):
            for k in (0, 1): e = b+q*3+k; f.append((e, e+1, e+4, e+3))
    pon("agave", malla("agave", v, f, m_agave, col, True), (x, y, piso_z))
if not (ficha or rollo):
    m_agave = verde("agave", (.05,.13,.10), (.10,.20,.15), (.19,.29,.20), .5, .05)
    silla(-1.02, -1.15, .42); silla(1.02, -1.15, -.42)
    torno("mesa", [(0,.40),(.23,.40),(.235,.405),(.235,.425),(.23,.43),(0,.43)], (0, -1.05, piso_z), madera)
    for i in range(3): a = i*2.094+.5; tubo("pm", [(.12*math.cos(a), -1.05+.12*math.sin(a), piso_z+.40), (.19*math.cos(a), -1.05+.19*math.sin(a), piso_z)], .008, negro, tipo_="POLY")
    torno("vaso", [(0,0),(.030,0),(.036,.10),(.033,.10),(.028,.008),(0,.008)], (.10, -1.12, piso_z+.43), vidrio)
    torno("jarra", [(0,0),(.05,0),(.066,.05),(.062,.11),(.040,.16),(.046,.20),(.042,.20),(.036,.16),(0,.14)], (-.07, -1.03, piso_z+.43), crema)
    agave(-2.45, -.50, .46); agave(2.45, -.50, .46); agave(2.02, -.36, .30)
    # serie de focos en dos ondas
    for x0, x1 in ((-3.4, 0), (0, 3.4)):
        pts = [(x0+(x1-x0)*i/24, -.42, 1.86-.20*(1-(2*i/24-1)**2)) for i in range(25)]; tubo("cable", pts, .004, negro)
        for i in range(2, 24, 4):
            x, y, z = pts[i]; torno("soquete", [(0,0),(.013,0),(.013,-.04),(0,-.04)], (x, y, z), negro)
            torno("foco", [(0,-.105),(.016,-.10),(.027,-.078),(.024,-.055),(.012,-.038),(0,-.038)], (x, y, z), foco_m)
            if noche: luz("lf", "POINT", (x, y-.05, z-.08), (0,0,-1), 5, (1,.62,.30), shadow_soft_size=.03)

    for o in sc.objects:  # la sombra de la serie de focos cruzaria la frase
        if o.name.split(".")[0] in ("cable", "soquete", "foco"): o.visible_shadow = False
    if not noche:  # por separado: el fondo sin muebles y los muebles sin fondo
        for o in (fondo if frente else [o for o in sc.objects if o not in fondo]): o.visible_camera = False
        sc.render.film_transparent = frente

# ---------- luz ----------
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True; bg = sc.world.node_tree.nodes["Background"]
if noche:
    bg.inputs[0].default_value = (.36,.46,.72,1); bg.inputs[1].default_value = .42
    for x in (-2.5, -1.5, -.5, .5, 1.5, 2.5): luz("piso", "SPOT", (x, -.32, .06), (0, .20, 1), 75, (1,.66,.34), spot_size=1.5, spot_blend=1, shadow_soft_size=.04)
    luz("frente", "AREA", (0, -5.0, 3.6), (0, 1, -.85), 250, (1,.80,.58), (5, 1.5))
elif rollo:
    bg.inputs[0].default_value = (.7,.8,1,1); bg.inputs[1].default_value = .7
    luz("sol", "SUN", (0,0,5), (.55,.62,-.75), 4.2, (1,.82,.6), angle=.02)
else:
    bg.inputs[0].default_value = (.62,.76,1,1); bg.inputs[1].default_value = .62
    luz("sol", "SUN", (0,0,5), (.55,.62,-.75), 5.4, (1,.80,.56), angle=.006)
    if not ficha:  # palma fuera de cuadro: solo se ve su sombra
        m = mat("palma", (.1,.2,.05), .6)
        for cx, cz, giro in ((-4.75, 4.35, -.12), (-4.8, 4.3, -.55), (-4.9, 4.2, -1.0)):
            v, f = [], []
            for i in range(24):
                q = i/23; c = Vector((2.4*q*math.cos(giro), 0, 2.4*q*math.sin(giro)-.5*q*q)); d = Vector((math.cos(giro), 0, math.sin(giro)-.9*q)).normalized(); lat = Vector((-d.z, 0, d.x)); an = .62*math.sin(math.pi*(q*.85+.12))
                for s in (-1, 1): b = len(v); e = c+(lat*s*.8+d*.65+Vector((0,0,-.18)))*an; v += [tuple(c-d*.022), tuple(c+d*.022), tuple(e)]; f.append((b, b+1, b+2))
            pon("palma", malla("palma", v, f, m), (cx, -2.0, cz)).visible_camera = False

# ---------- camara ----------
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co; cam.sensor_width = 36
r = sc.render; r.engine = "CYCLES"; r.resolution_percentage = 100; r.resolution_x = ancho; alto = .5
if rollo: cam.type = "ORTHO"; cam.ortho_scale = 2.12; alto = .36/2.12; co.location = (0, -4, .15); co.rotation_euler = (math.pi/2, 0, 0); sc.render.film_transparent = True
elif ficha:
    alto = .75; cam.lens = 50; cam.dof.use_dof = True; cam.dof.aperture_fstop = 5.6
    ojo, mira = (((.10, -1.35, .30), (0, -.72, .015)) if tipo == "pasto" else ((-.62, -.98, 1.02), (.02, 0, .93)))
    co.location = ojo; co.rotation_euler = (Vector(mira)-Vector(ojo)).to_track_quat("-Z", "Y").to_euler(); cam.dof.focus_distance = (Vector(mira)-Vector(ojo)).length
else: co.location = (0, -D, CZ); co.rotation_euler = (math.pi/2, 0, 0); cam.lens = 36*D/W; cam.shift_y = (Z0+H/2-CZ)/W
r.resolution_y = round(ancho*alto)
try:
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "ONEAPI"; pr.get_devices()
    ds = [d for d in pr.devices if d.type == "ONEAPI"]
    for d in pr.devices: d.use = d.type == "ONEAPI"
    if ds: sc.cycles.device = "GPU"
    print("GPU", [d.name for d in ds])
except Exception as e: print("CPU", e)
sc.cycles.samples = muestras; sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"; sc.cycles.max_bounces = 6
sc.cycles.sample_clamp_indirect = 4; sc.cycles.use_light_tree = True
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .35
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA" if rollo or frente else "RGB"
r.filepath = salida; bpy.ops.render.render(write_still=True)
