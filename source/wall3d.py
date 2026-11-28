# Blender scene: 3D "Linux Mint 27" wallpaper modelled on the Mint 17.3 KDE desktop.
# usage: blender -b --factory-startup --python wall3d.py -- MODE OUT.png W H SAMPLES LOGO.svg GLYPHDIR
#   GLYPHDIR holds linux_fill.svg, mint_fill.svg, 27_fill.svg (made by glyphs.py + inkscape)
import bpy, bmesh, math, sys, addon_utils
from mathutils import Vector, Matrix

mode, out, W, H, samples, logo_svg, gdir = sys.argv[sys.argv.index('--') + 1:]
W, H, samples = int(W), int(H), int(samples)
dark = mode == 'dark'

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
addon_utils.enable('io_curve_svg', default_set=True)

def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1.0,)

def mat(name, color, metal=0.0, rough=0.4, coat=0.0, spec=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = srgb(color)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = 0.04
    b.inputs['Specular IOR Level'].default_value = spec
    return m

def brushed(name, color, rough_lo, rough_hi, mode='linear', bump=0.04):
    """Brushed aluminium: fine streaks from stretched noise drive roughness and a faint bump.
    mode 'linear' brushes along the local X axis of the object set later as `coord_object`;
    mode 'radial' brushes in concentric rings around its local Z axis (a machined disc)."""
    m = mat(name, color, metal=1.0, rough=rough_lo)
    nt = m.node_tree; N = nt.nodes.new; L = nt.links.new
    b = nt.nodes['Principled BSDF']
    tc = N('ShaderNodeTexCoord'); noise = N('ShaderNodeTexNoise')
    noise.inputs['Detail'].default_value = 10; noise.inputs['Roughness'].default_value = 0.7
    if mode == 'linear':
        mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.5, 700.0, 700.0)
        L(tc.outputs['Object'], mp.inputs['Vector']); L(mp.outputs['Vector'], noise.inputs['Vector'])
    else:
        sep = N('ShaderNodeSeparateXYZ'); comb = N('ShaderNodeCombineXYZ')
        ln = N('ShaderNodeVectorMath'); ln.operation = 'LENGTH'
        mul = N('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 900.0
        noise.noise_dimensions = '1D'
        L(tc.outputs['Object'], sep.inputs[0]); L(sep.outputs['X'], comb.inputs['X']); L(sep.outputs['Y'], comb.inputs['Y'])
        L(comb.outputs[0], ln.inputs[0]); L(ln.outputs['Value'], mul.inputs[0]); L(mul.outputs[0], noise.inputs['W'])
    mr = N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.3; mr.inputs['From Max'].default_value = 0.7
    mr.inputs['To Min'].default_value = rough_lo; mr.inputs['To Max'].default_value = rough_hi
    L(noise.outputs['Fac'], mr.inputs['Value']); L(mr.outputs['Result'], b.inputs['Roughness'])
    bp = N('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = 0.002
    L(noise.outputs['Fac'], bp.inputs['Height']); L(bp.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Anisotropic'].default_value = 0.0
    m['tc'] = tc.name
    return m

def coord_object(m, obj):
    m.node_tree.nodes[m['tc']].object = obj

GREEN = '#30BA78'
chrome = mat('chrome', '#dfe2e5', metal=1.0, rough=0.06)                    # gear and LM: polished
alu = brushed('alu', '#c9cdd1', 0.16, 0.30, 'linear')                       # "Linux": brushed along the word
disc = brushed('disc', '#cdd1d5', 0.15, 0.27, 'radial', bump=0.05)          # version medallion: machined rings
green = mat('green', GREEN, rough=0.16, coat=1.0)
badge_m = mat('badge', '#2fb574', rough=0.04, coat=1.0)
_bb = badge_m.node_tree.nodes['Principled BSDF']
_bb.inputs['Transmission Weight'].default_value = 0.35                     # glossy acrylic, like the original badge
_bb.inputs['IOR'].default_value = 1.49
floor_col = '#202326' if dark else '#d4d5d7'
floor_m = mat('floor', floor_col, rough=0.62 if dark else 0.9, spec=0.22 if dark else 0.15)

# camera (tuned against the 17.3 original: subject in the upper half, lots of floor below)
CAM_LENS, CAM_LOC, CAM_PITCH, CAM_YAW, CAM_SHIFT = 52, (0.2, -19.0, 6.2), 9.0, 0.0, (-0.07, -0.21)

# ---------------------------------------------------------------- floor: seamless studio sweep
fl = bpy.data.objects.new('floor', bpy.data.meshes.new('floor')); scene.collection.objects.link(fl)
bm = bmesh.new()
segs, depth, back_y, radius, height, width = 40, 30.0, 10.0, 6.0, 80.0, 160.0
pts = [(-depth, 0.0)] + [(back_y - radius + radius * math.sin(t * math.pi / 2), radius - radius * math.cos(t * math.pi / 2))
                         for t in (i / segs for i in range(segs + 1))] + [(back_y, height)]
rows = [[bm.verts.new((x, y, z)) for (y, z) in pts] for x in (-width / 2, width / 2)]
for i in range(len(pts) - 1):
    bm.faces.new((rows[0][i], rows[1][i], rows[1][i + 1], rows[0][i + 1]))
bm.to_mesh(fl.data); bm.free()
for p in fl.data.polygons: p.use_smooth = True
fl.data.materials.append(floor_m)

# ---------------------------------------------------------------- helpers
def import_svg(path):
    before = set(bpy.data.objects)
    bpy.ops.import_curve.svg(filepath=path)
    return [o for o in bpy.data.objects if o not in before and o.type == 'CURVE']

def bbox(objs):
    bpy.context.view_layer.update()
    ps = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    return (Vector((min(p.x for p in ps), min(p.y for p in ps), min(p.z for p in ps))),
            Vector((max(p.x for p in ps), max(p.y for p in ps), max(p.z for p in ps))))

def svg_solid(path, height, depth, material, bevel=0.012):
    """Import an SVG outline, scale it to `height` (world units), extrude to total `depth`.
    Returns (empty, width); the empty's origin is the glyphs' bottom-left, back face on local z=0."""
    objs = import_svg(path)
    lo, hi = bbox(objs)
    s = height / (hi.y - lo.y)
    root = bpy.data.objects.new('svg', None); scene.collection.objects.link(root)
    for o in objs:
        o.data.dimensions = '2D'; o.data.fill_mode = 'BOTH'
        o.data.extrude = depth / 2 / s
        o.data.bevel_depth = bevel / s; o.data.bevel_resolution = 4
        o.data.materials.clear(); o.data.materials.append(material)
        o.location = (o.location.x - lo.x, o.location.y - lo.y, depth / 2 / s)
        o.parent = root
    root.scale = (s, s, s)
    bpy.context.view_layer.update()
    return root, (hi.x - lo.x) * s

# ---------------------------------------------------------------- logo (gear + badge + LM)
curves = import_svg(logo_svg)
curves.sort(key=lambda o: -o.dimensions.x * o.dimensions.y)
gear, badge, lm = curves[:3]
for o, ext, z, m in ((gear, 0.0017, 0.0, chrome), (badge, 0.0011, 0.0022, badge_m), (lm, 0.0011, 0.0042, chrome)):
    o.data.dimensions = '2D'; o.data.fill_mode = 'BOTH'
    o.data.extrude = ext; o.data.bevel_depth = 0.00022; o.data.bevel_resolution = 4
    o.data.materials.clear(); o.data.materials.append(m)
    o.location.z = z
lo, hi = bbox(curves[:3])
logo = bpy.data.objects.new('logo', None); scene.collection.objects.link(logo)
for o in curves[:3]:
    o.parent = logo
    o.location.x -= (lo.x + hi.x) / 2
    o.location.y -= lo.y
S = 44.0
logo.scale = (S, S, S)
logo.rotation_euler = (math.radians(90), 0, math.radians(24))
logo.location = (-3.9, 3.4, 0.0)

# ---------------------------------------------------------------- word "LinuX Mint"
CAP, DEPTH = 1.12, 0.40                     # deep extrusion like the original
word = bpy.data.objects.new('word', None); scene.collection.objects.link(word)
linux, wl = svg_solid(gdir + '/linux_fill.svg', CAP, DEPTH, alu)
mint, wm = svg_solid(gdir + '/mint_fill.svg', CAP, DEPTH, green)
gap = 0.07
for o in (linux, mint):
    o.parent = word
mint.location.x = wl + gap
total = wl + gap + wm
word.rotation_euler = (math.radians(90), 0, math.radians(-45))
word.location = (-0.75, 0.6, 0.0)

# ---------------------------------------------------------------- medallion: open ring + "27", lying almost flat
R_OUT, R_IN, THICK = 0.74, 0.58, 0.11
MED_TILT = 10
med = bpy.data.objects.new('medallion', None); scene.collection.objects.link(med)
ring = bpy.data.objects.new('ring', bpy.data.meshes.new('ring')); scene.collection.objects.link(ring)
bm = bmesh.new()
n = 160
ob_ = [bm.verts.new((R_OUT * math.cos(2 * math.pi * i / n), R_OUT * math.sin(2 * math.pi * i / n), 0)) for i in range(n)]
ib_ = [bm.verts.new((R_IN * math.cos(2 * math.pi * i / n), R_IN * math.sin(2 * math.pi * i / n), 0)) for i in range(n)]
ot_ = [bm.verts.new((v.co.x, v.co.y, THICK)) for v in ob_]
it_ = [bm.verts.new((v.co.x, v.co.y, THICK)) for v in ib_]
for i in range(n):
    j = (i + 1) % n
    bm.faces.new((ot_[i], ot_[j], it_[j], it_[i]))
    bm.faces.new((ib_[i], ib_[j], ob_[j], ob_[i]))
    bm.faces.new((ob_[i], ob_[j], ot_[j], ot_[i]))
    bm.faces.new((it_[i], it_[j], ib_[j], ib_[i]))
bm.normal_update(); bm.to_mesh(ring.data); bm.free()
for p in ring.data.polygons: p.use_smooth = True
b = ring.modifiers.new('bevel', 'BEVEL'); b.width = 0.022; b.segments = 5; b.limit_method = 'ANGLE'
ring.data.materials.append(disc); ring.parent = med
digits, wd = svg_solid(gdir + '/27_fill.svg', 0.60, 0.16, disc, bevel=0.012)
digits.parent = med
digits.location = (-wd / 2, -0.30, 0.0)
bpy.context.view_layer.update()
M3 = word.matrix_world.to_3x3()
dirx = (M3 @ Vector((1, 0, 0))).normalized(); dirx.z = 0; dirx.normalize()
front = (M3 @ Vector((0, 0, 1))).normalized(); front.z = 0; front.normalize()   # towards the camera
contact = word.matrix_world @ Vector((total, 0, DEPTH))     # front-bottom corner of the "t"
# leans back against the front of the "t": far edge raised (faces the viewer), left edge a little higher
med.matrix_world = (Matrix.Translation(contact + dirx * (R_OUT * 1.00) - front * (R_OUT * 0.15))
                    @ Matrix.Rotation(math.radians(-8), 4, 'Z')
                    @ Matrix.Rotation(math.radians(MED_TILT), 4, 'X') @ Matrix.Rotation(math.radians(3), 4, 'Y'))
bpy.context.view_layer.update()
lo, hi = bbox([ring])
med.location.z += -lo.z + 0.002

coord_object(alu, word); coord_object(disc, med)

# ---------------------------------------------------------------- camera
cam_d = bpy.data.cameras.new('cam'); cam_d.lens = CAM_LENS
cam = bpy.data.objects.new('cam', cam_d); scene.collection.objects.link(cam)
cam.location = CAM_LOC
cam.rotation_euler = (math.radians(90 - CAM_PITCH), 0, math.radians(CAM_YAW))
# framing is tuned for 16:10 (like the 1920x1200 original); for other aspect ratios keep the same
# headroom above the logo and let the floor below absorb the difference
cam_d.sensor_fit = 'HORIZONTAL'
cam_d.shift_x = CAM_SHIFT[0]
cam_d.shift_y = CAM_SHIFT[1] + (0.625 - H / W) / 2
scene.camera = cam
tgt = bpy.data.objects.new('tgt', None); scene.collection.objects.link(tgt)
tgt.location = (0.4, 1.0, 1.0)                    # aim point for the lights and the focus distance
cam_d.dof.use_dof = True; cam_d.dof.focus_object = tgt; cam_d.dof.aperture_fstop = 8.0

# ---------------------------------------------------------------- lights + world
def area(name, loc, size, energy, color='#ffffff', aim=None, spread=180):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = energy; l.color = srgb(color)[:3]
    l.spread = math.radians(spread)
    o = bpy.data.objects.new(name, l); scene.collection.objects.link(o); o.location = loc
    o.visible_camera = False
    target = tgt
    if aim is not None:
        target = bpy.data.objects.new(name + '_aim', None); scene.collection.objects.link(target); target.location = aim
    t = o.constraints.new('TRACK_TO'); t.target = target; t.track_axis = 'TRACK_NEGATIVE_Z'; t.up_axis = 'UP_Y'
    return o

world = bpy.data.worlds.new('w'); scene.world = world; world.use_nodes = True
nt = world.node_tree
def studio_world(cam_col, cam_str, bands):
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB'); mr = nt.nodes.new('ShaderNodeMapRange')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], mr.inputs[0])
    mr.inputs['From Min'].default_value = -1; mr.inputs['From Max'].default_value = 1
    nt.links.new(mr.outputs[0], ramp.inputs[0])
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = bands[0]
    els[1].position, els[1].color = bands[-1]
    for pos, col in bands[1:-1]:
        e = els.new(pos); e.color = col
    refl = nt.nodes.new('ShaderNodeBackground'); nt.links.new(ramp.outputs[0], refl.inputs['Color'])
    camb = nt.nodes.new('ShaderNodeBackground'); camb.inputs['Color'].default_value = cam_col; camb.inputs['Strength'].default_value = cam_str
    lp = nt.nodes.new('ShaderNodeLightPath'); mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs[0])
    nt.links.new(refl.outputs[0], mix.inputs[1]); nt.links.new(camb.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes['World Output'].inputs['Surface'])
g = lambda v: (v, v, v, 1)

if dark:
    studio_world(srgb('#101214'), 0.4, [(0.0, g(0.0)), (0.46, g(0.03)), (0.52, g(0.45)), (0.58, g(0.05)), (0.70, g(1.0)), (0.80, g(0.08)), (1.0, g(1.4))])
    area('key', (8, -7, 10), 7, 1500)
    area('rim', (2.5, 4.4, 2.6), 1.6, 110, GREEN)
    area('rim2', (-4.6, 5.0, 2.4), 1.6, 90, GREEN)
    area('fill', (-9, -6, 4), 8, 120)
else:
    # mostly white surroundings with a soft grey horizon so polished and brushed metal still read
    studio_world(srgb('#f1f2f3'), 0.55, [(0.0, g(0.20)), (0.45, g(0.25)), (0.50, g(0.50)), (0.54, g(0.22)), (0.62, g(0.9)), (0.80, g(0.7)), (1.0, g(1.0))])
    # key: big softbox to the right, aimed left across the set (shadows fall left, left wall brightest,
    # right wall falls off), as in the 17.3 original
    area('key', (11, -3, 7), 6, 1150, aim=(-6, 3, 0.5), spread=90)
    area('wall', (-2, -2, 9), 8, 320, aim=(-9, 10, 4), spread=60)    # washes the left backdrop, as in the original
    area('fill', (0, -17, 9), 16, 950, aim=(0, -6, 0), spread=100)   # big front fill: even near floor, readable faces
    area('top', (0, 2, 12), 10, 110)               # overhead softbox for the top faces
# ---------------------------------------------------------------- render
scene.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'ONEAPI'; prefs.get_devices()
for d in prefs.devices: d.use = d.type == 'ONEAPI'
scene.cycles.device = 'GPU'
scene.cycles.samples = samples
scene.cycles.use_denoising = True
scene.render.resolution_x = W; scene.render.resolution_y = H; scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'Medium High Contrast'
scene.view_settings.exposure = -1.0 if not dark else 0.0
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_depth = '16'
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print('RENDERED', out)
