"""Builds the Stone node group: a solid cut by random planes, then roughened. Imported by the other scripts."""
import bpy, math

def group(name):
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.is_modifier = True; I = g.interface
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    def S(p, n, t, d=None, lo=None, hi=None, sub=None, tip=''):
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t, parent=p); s.description = tip
        if sub: s.subtype = sub
        if d is not None: s.default_value = d
        if lo is not None: s.min_value = lo
        if hi is not None: s.max_value = hi
        return s
    return g, I, S


class Nodes:
    """Short names for adding maths and geometry nodes."""
    def __init__(self, g): self.g, self.n, self.gi = g, 0, None; self.gi = self.N('NodeGroupInput').outputs
    def N(self, t, **k):
        n = self.g.nodes.new(t); self.n += 1; n.location = ((self.n % 40) * 190, -(self.n // 40) * 320)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def L(self, a, b): self.g.links.new(a, b)
    def put(self, v, s):
        if isinstance(v, (int, float, tuple)): s.default_value = v
        else: self.L(v, s)
    def m(self, op, *a):
        n = self.N('ShaderNodeMath', operation=op)
        for i, v in enumerate(a): self.put(v, n.inputs[i])
        return n.outputs[0]
    def add(self, *a): return a[0] if len(a) == 1 else self.m('ADD', a[0], self.add(*a[1:]))
    def mul(self, *a): return a[0] if len(a) == 1 else self.m('MULTIPLY', a[0], self.mul(*a[1:]))
    def sub(self, a, b): return self.m('SUBTRACT', a, b)
    def div(self, a, b): return self.m('DIVIDE', a, b)
    def mn(self, a, b): return self.m('MINIMUM', a, b)
    def mx(self, a, b): return self.m('MAXIMUM', a, b)
    def ab(self, a): return self.m('ABSOLUTE', a)
    def pw(self, a, b): return self.m('POWER', self.mx(a, 0.), b)
    def gt(self, a, b): return self.m('GREATER_THAN', a, b)
    def lt(self, a, b): return self.m('LESS_THAN', a, b)
    def cl(self, v, a=0., b=1.): return self.mn(self.mx(v, a), b)
    def sw(self, f, a, b): return self.add(self.mul(self.sub(1., f), a), self.mul(f, b))
    def ease(self, v, a, b):   # smooth 0 to 1 as v goes from a to b
        t = self.cl(self.div(self.sub(v, a), self.sub(b, a))); return self.mul(t, t, self.sub(3., self.mul(2., t)))
    def gauss(self, t): return self.m('EXPONENT', self.mul(t, t, -1.))
    def xyz(self, a, b, c):
        n = self.N('ShaderNodeCombineXYZ'); [self.put(v, n.inputs[i]) for i, v in enumerate((a, b, c))]; return n.outputs[0]
    def sep(self, v): n = self.N('ShaderNodeSeparateXYZ'); self.L(v, n.inputs[0]); return n.outputs[:3]
    def rnd(self, i, a=0., b=1.):
        c = self.N('FunctionNodeInputInt'); c.integer = i; n = self.N('FunctionNodeRandomValue', data_type='FLOAT'); f = [s for s in n.inputs if s.type == 'VALUE']; f[0].default_value = a; f[1].default_value = b
        self.L(c.outputs[0], n.inputs['ID']); self.L(self.gi['Seed'], n.inputs['Seed']); return [o for o in n.outputs if o.type == 'VALUE'][0]
    def choose(self, sock, names):
        n = self.N('GeometryNodeMenuSwitch', data_type='INT'); n.enum_items.clear()
        for i, q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value = i
        self.L(self.gi[sock], n.inputs[0]); return n.outputs[0]
    def pick(self, idx, *v):
        n = self.N('GeometryNodeIndexSwitch', data_type='FLOAT'); [n.index_switch_items.new() for _ in v[2:]]; self.L(idx, n.inputs[0]); [self.put(q, n.inputs[i + 1]) for i, q in enumerate(v)]; return n.outputs[0]
    def noise(self, p, f, det=2., o=0.):   # about -1 to 1
        off = [self.rnd(q, 0., 60.) for q in (1, 2, 3)]; n = self.N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = det
        f = f if isinstance(f, tuple) else (f,) * 3; self.L(self.xyz(*(self.add(self.mul(v, f[q]), off[q], o * (q + 1)) for q, v in enumerate(p))), n.inputs['Vector']); return self.mul(self.sub(n.outputs[0], .5), 2.4)
    def cells(self, p, size, smooth=.2):   # distance to the middle of each dent
        v = self.N('ShaderNodeTexVoronoi', voronoi_dimensions='3D', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = 1.; v.inputs['Randomness'].default_value = .9; v.inputs['Smoothness'].default_value = smooth
        size = size if isinstance(size, tuple) else (size,) * 3; self.L(self.xyz(*(self.add(self.div(q, size[w]), self.rnd(w + 5, 0., 60.)) for w, q in enumerate(p))), v.inputs['Vector']); return v.outputs['Distance']
    def keep(self, geo, vals, domain='POINT'):   # stores values so that later nodes see the originals
        c = self.N('GeometryNodeCaptureAttribute', domain=domain); [c.capture_items.new('FLOAT', q) for q in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[q]) for q, v in vals.items()]; return c.outputs[0], c.outputs
    def move(self, geo, pos): n = self.N('GeometryNodeSetPosition'); self.L(geo, n.inputs['Geometry']); self.L(pos, n.inputs['Position']); return n.outputs[0]
    def store(self, geo, name, v, t='FLOAT', domain='POINT'):
        q = self.N('GeometryNodeStoreNamedAttribute', data_type=t, domain=domain); q.inputs['Name'].default_value = name; self.L(geo, q.inputs['Geometry']); self.L(v, next(s for s in q.inputs if s.name == 'Value' and s.enabled)); return q.outputs[0]
    def named(self, name): n = self.N('GeometryNodeInputNamedAttribute', data_type='FLOAT'); n.inputs['Name'].default_value = name; return n.outputs['Attribute']
    def on_face(self, v): n = self.N('GeometryNodeFieldOnDomain', data_type='FLOAT', domain='FACE'); self.L(v, n.inputs[0]); return n.outputs[0]
    def paint(self, geo, mat, where=None):
        n = self.N('GeometryNodeSetMaterial'); self.L(geo, n.inputs['Geometry']); self.L(self.gi[mat], n.inputs['Material'])
        if where is not None: self.L(where, n.inputs['Selection'])
        return n.outputs[0]
    def finish(self, geo, smooth, angle):
        n = self.N('GeometryNodeSetShadeSmooth'); self.L(geo, n.inputs[0]); self.L(smooth, n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); geo = n.outputs[0]
        n = self.N('GeometryNodeSetShadeSmooth', domain='EDGE'); self.L(geo, n.inputs[0]); self.L(self.lt(self.N('GeometryNodeInputMeshEdgeAngle').outputs[0], angle), n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); self.L(n.outputs[0], self.N('NodeGroupOutput').inputs[0])


def new(name, g, col, **k):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); col.objects.link(o); md = o.modifiers.new(g.name, 'NODES'); md.node_group = g; setin(md, **k); return o


def setin(md, **k):
    ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for n, v in k.items(): getattr(md.properties.inputs, ids[n.replace('_', ' ')]).value = v


def build():
    g, I, S = group('Stone')
    p = I.new_panel('Size'); S(p, 'Length', 'Float', .22, .01, 5, 'DISTANCE'); S(p, 'Width', 'Float', .17, .01, 5, 'DISTANCE'); S(p, 'Height', 'Float', .13, .005, 5, 'DISTANCE')
    p = I.new_panel('Shape'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different stone for each number'); S(p, 'Roundness', 'Float', .45, 0, 1, 'FACTOR', '0 is freshly broken, 1 is worn smooth by a river'); S(p, 'Flat faces', 'Float', .15, 0, 1, 'FACTOR', 'Flattens the top and the underside')
    p = I.new_panel('Surface')
    for n, d, tip in (('Lumps', .5, 'Broad, uneven swellings'), ('Roughness', .5, 'Small, gritty bumps'), ('Chips', .4, 'Pieces knocked off the edges'), ('Cracks', .25, 'Hero and Standard only')): S(p, n, 'Float', d, 0, 1, 'FACTOR', tip)
    S(p, 'Soot', 'Float', 0., 0, 1, 'FACTOR', 'Smoke black on the +X side, which should face the fire')
    p = I.new_panel('Materials'); S(p, 'Stone', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = Nodes(g); gi, m, add, mul, sub, div, mn, mx, ab, cl, pick = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.ab, q.cl, q.pick
    lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); hero = pick(lvl, 1., 0., 0.); mid = pick(lvl, 1., 1., 0.); dims = [gi['Length'], gi['Width'], gi['Height']]; size = div(add(*dims), 3.)
    cu = q.N('GeometryNodeMeshCube'); cu.inputs[0].default_value = (1., 1., 1.); n = pick(lvl, cl(m('ROUND', mul(size, 1050.)), 70., 260.), 20., 6.); [q.L(n, cu.inputs[i]) for i in (1, 2, 3)]
    d = [m('TANGENT', mul(c, math.pi / 2)) for c in q.sep(q.N('GeometryNodeInputPosition').outputs[0])]; ln = m('SQRT', add(*(mul(c, c) for c in d))); d = [div(c, ln) for c in d]   # spread evenly over a ball
    # each plane cuts a flat face. Adding powers instead of taking the nearest plane rounds the edges between them
    power = mul(2.6, q.m('POWER', 20., sub(1., gi['Roundness']))); K = 13; terms = []
    for i in range(K):
        z = 1 - 2 * (i + .5) / K; r = math.sqrt(1 - z * z); a = i * 2.399963; f = (r * math.cos(a), r * math.sin(a), z)
        v = [add(f[k], q.rnd(100 + i * 4 + k, -.38, .38)) for k in range(3)]; l = m('SQRT', add(*(mul(c, c) for c in v))); terms.append(q.pw(div(add(*(mul(c, e) for c, e in zip(v, d))), mul(l, q.rnd(103 + i * 4, .74, 1.02))), power))
    near = q.sw(gi['Flat faces'], 1.25, .42); terms += [q.pw(div(d[2], near), power), q.pw(div(mul(d[2], -1.), near), power)]
    total = add(*terms); top = terms[0]
    for t in terms[1:]: top = mx(top, t)
    rad = m('POWER', total, div(-1., power)); edge = cl(mul(sub(1., div(top, total)), 2.))   # 1 on an edge, 0 in the middle of a face
    geo, C = q.keep(cu.outputs[0], dict(edge=edge)); geo = q.move(geo, q.xyz(*(mul(c, rad) for c in d)))
    st = q.N('GeometryNodeAttributeStatistic', data_type='FLOAT_VECTOR', domain='POINT'); q.L(geo, st.inputs[0]); q.L(q.N('GeometryNodeInputPosition').outputs[0], next(s for s in st.inputs if s.name == 'Attribute' and s.enabled)); lo, hi = (q.sep(next(o for o in st.outputs if o.name == k and o.enabled)) for k in ('Min', 'Max'))
    P = [mul(sub(div(sub(c, a), sub(b, a)), .5), e) for c, a, b, e in zip(q.sep(q.N('GeometryNodeInputPosition').outputs[0]), lo, hi, dims)]; geo = q.move(geo, q.xyz(*P))   # exactly the size asked for
    nr = q.sep(q.N('GeometryNodeInputNormal').outputs[0]); at = q.sep(q.N('GeometryNodeInputPosition').outputs[0]); geo, F = q.keep(geo, dict(nx=nr[0], ny=nr[1], nz=nr[2], x=at[0], y=at[1], z=at[2])); at = (F['x'], F['y'], F['z']); rel = tuple(div(c, size) for c in at)
    sharp = sub(1.15, gi['Roundness']); lump = mul(q.noise(rel, 2.3, 3., 3.), size, .045, gi['Lumps'])
    h = q.cells(rel, .22, .05); chip = mul(cl(sub(.62, h)), C['edge'], size, -.075, gi['Chips'], mx(q.noise(rel, 2.7, 1., 21.), 0.), sharp, mid)
    layer = mul(q.noise((mul(rel[0], .5), mul(rel[1], .5), mul(rel[2], 3.)), 3., 4., 13.), size, .012, sharp, mid)
    grit = mul(add(mul(q.noise(at, 90., 4., 5.), .0016), mul(q.noise(at, 420., 3., 9.), .0005)), gi['Roughness'], mid)
    warp = [add(c, mul(q.noise(rel, 3.2, 3., 31. + i * 7), .10)) for i, c in enumerate(rel)]; vo = q.N('ShaderNodeTexVoronoi', voronoi_dimensions='3D', feature='DISTANCE_TO_EDGE'); vo.inputs['Scale'].default_value = 1.15; q.L(q.xyz(*(add(c, q.rnd(61 + i, 0., 50.)) for i, c in enumerate(warp))), vo.inputs['Vector'])
    where = cl(mul(add(q.noise(rel, 1.7, 1., 41.), sub(mul(gi['Cracks'], 1.6), .8)), 3.)); crack = mul(cl(sub(1., div(vo.outputs[0], pick(lvl, .012, .03, .03)))), where, mid, q.gt(gi['Cracks'], .001))
    push = add(lump, chip, layer, grit, mul(crack, size, -.014)); geo = q.move(geo, q.xyz(*(add(c, mul(push, F[k])) for c, k in zip(at, ('nx', 'ny', 'nz')))))
    # box-mapped UVs, one unit to the metre. The stone material doesn't need them
    ax = [ab(q.on_face(F[k])) for k in ('nx', 'ny', 'nz')]; isx = mul(q.gt(ax[0], ax[1]), q.gt(ax[0], ax[2])); isz = mul(q.gt(ax[2], ax[0]), q.gt(ax[2], ax[1])); shift = q.rnd(71, 0., 3.); U = add(q.sw(isx, at[0], at[1]), shift); V = add(q.sw(isz, at[2], at[1]), shift, 1.); V = add(V, 0.)
    wear = cl(mul(C['edge'], add(.8, mul(q.noise(rel, 9., 2., 51.), .5)), mid)); cav = cl(add(crack, mul(cl(mul(chip, div(-60., size))), .25)))
    soot = cl(mul(gi['Soot'], add(.35, div(at[0], gi['Length']), mul(F['nx'], .55), mul(F['nz'], .15), mul(q.noise(rel, 3., 3., 57.), .45)), 1.9))
    for n, val, ty, dom in (('UVMap', q.xyz(U, V, 0.), 'FLOAT2', 'CORNER'), ('wear', wear, 'FLOAT', 'POINT'), ('cavity', cav, 'FLOAT', 'POINT'), ('soot', soot, 'FLOAT', 'POINT')): geo = q.store(geo, n, val, ty, dom)
    q.finish(q.paint(geo, 'Stone'), q.gt(mid, -1.), 1.1); menu.default_value = 'Hero'; return g
