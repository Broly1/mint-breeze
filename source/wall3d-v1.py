# Blender scene: 3D "Linux Mint 27" wallpaper inspired by the Mint 17.3 KDE desktop.
# usage: blender -b --factory-startup --python wall3d.py -- MODE OUT.png W H SAMPLES LOGO.svg FONT.ttf
import bpy, math, sys, addon_utils
from mathutils import Vector

mode, out, W, H, samples, logo_svg, font_path = sys.argv[sys.argv.index('--') + 1:]
W, H, samples = int(W), int(H), int(samples)
dark = mode == 'dark'

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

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
    b.inputs['Coat Roughness'].default_value = 0.05
    b.inputs['Specular IOR Level'].default_value = spec
    return m

GREEN = '#30BA78'
chrome = mat('chrome', '#d2d6da', metal=1.0, rough=0.10)
green = mat('green', GREEN, rough=0.28, coat=1.0)
white = mat('white', '#f4f5f6', rough=0.32, coat=0.4)
gear_m = mat('gear', '#eef0f2', rough=0.25, coat=0.6) if not dark else mat('gear', '#e2e5e8', rough=0.3, coat=0.7)
floor_col = '#1a1d20' if dark else '#d9dbdd'
floor_m = mat('floor', floor_col, rough=0.24 if dark else 0.85, spec=0.35 if dark else 0.2)

# ---- floor with a curved backdrop (seamless studio sweep)
bpy.ops.mesh.primitive_plane_add(size=1)
fl = bpy.context.object
me = fl.data
import bmesh
bm = bmesh.new()
segs, depth, back_y, radius, height, width = 40, 30.0, 9.0, 6.0, 30.0, 120.0
prof = []
for i in range(segs + 1):  # flat part then arc then wall
    t = i / segs
    a = t * math.pi / 2
    prof.append((back_y - radius + radius * math.sin(a), radius - radius * math.cos(a)))
pts = [(-depth, 0.0)] + prof + [(back_y, height)]
rows = []
for x in (-width / 2, width / 2):
    rows.append([bm.verts.new((x, y, z)) for (y, z) in pts])
for i in range(len(pts) - 1):
    bm.faces.new((rows[0][i], rows[1][i], rows[1][i + 1], rows[0][i + 1]))
bm.to_mesh(me); bm.free()
for p in me.polygons: p.use_smooth = True
fl.data.materials.append(floor_m)

# ---- logo from the flat SVG (gear, badge, LM)
addon_utils.enable('io_curve_svg', default_set=True)
before = set(bpy.data.objects)
bpy.ops.import_curve.svg(filepath=logo_svg)
curves = [o for o in bpy.data.objects if o not in before and o.type == 'CURVE']
curves.sort(key=lambda o: -o.dimensions.x * o.dimensions.y)  # gear biggest, then badge, then LM
gear, badge, lm = curves[:3]
S = 39.0
for o, ext, z, m in ((gear, 0.0016, 0.0, gear_m), (badge, 0.0012, 0.0024, green), (lm, 0.0008, 0.0040, white)):
    o.data.dimensions = '2D'
    o.data.fill_mode = 'BOTH'
    o.data.extrude = ext
    o.data.bevel_depth = 0.00018
    o.data.bevel_resolution = 3
    o.data.materials.clear(); o.data.materials.append(m)
    o.location.z = z
bpy.context.view_layer.update()
xs = [v for o in curves[:3] for v in (o.matrix_world @ Vector(c) for c in o.bound_box)]
minx, maxx = min(p.x for p in xs), max(p.x for p in xs)
miny = min(p.y for p in xs)
logo = bpy.data.objects.new('logo', None); scene.collection.objects.link(logo)
for o in curves[:3]:
    o.parent = logo
    o.location.x -= (minx + maxx) / 2
    o.location.y -= miny
logo.scale = (S, S, S)
logo.rotation_euler = (math.radians(90), 0, math.radians(18))
logo.location = (-3.25, 2.9, 0.0)
for o in curves[:3]:
    for p in o.data.splines: pass

# ---- 3D text
font = bpy.data.fonts.load(font_path)
def text(body, m, size, ext):
    cu = bpy.data.curves.new(body, 'FONT')
    cu.body = body; cu.font = font; cu.size = size
    cu.extrude = ext; cu.bevel_depth = 0.012; cu.bevel_resolution = 3
    cu.space_character = 0.96
    ob = bpy.data.objects.new(body, cu); scene.collection.objects.link(ob)
    ob.data.materials.append(m)
    return ob

grp = bpy.data.objects.new('word', None); scene.collection.objects.link(grp)
linux = text('Linux', chrome, 1.55, 0.16)
mint = text('Mint', green, 1.55, 0.16)
bpy.context.view_layer.update()
gap = 0.16
linux.parent = grp; mint.parent = grp
mint.location.x = linux.dimensions.x + gap
total = mint.location.x + mint.dimensions.x

# ---- version medallion "27"
bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=0.62, depth=0.12)
disc = bpy.context.object; disc.data.materials.append(chrome)
bpy.ops.object.shade_smooth()
bev = disc.modifiers.new('bev', 'BEVEL'); bev.width = 0.03; bev.segments = 4
bpy.ops.mesh.primitive_torus_add(major_radius=0.62, minor_radius=0.06, major_segments=128, minor_segments=24)
rim = bpy.context.object; rim.data.materials.append(chrome); bpy.ops.object.shade_smooth()
num = text('27', green, 0.78, 0.05)
num.data.align_x = 'CENTER'; num.data.align_y = 'CENTER'
num.location = (0, 0, 0.06)
med = bpy.data.objects.new('medallion', None); scene.collection.objects.link(med)
for o in (disc, rim, num): o.parent = med
med.parent = grp
med.location = (total + 0.78, 0.62, 0.05)
med.rotation_euler = (0, math.radians(-8), 0)
med.scale = (1, 1, 1)

grp.rotation_euler = (math.radians(90), 0, math.radians(-24))
grp.location = (-1.25, 0.4, 0.0)
# text objects stand on their baseline; medallion stands upright on its rim

# ---- camera
cam_d = bpy.data.cameras.new('cam'); cam_d.lens = 38
cam = bpy.data.objects.new('cam', cam_d); scene.collection.objects.link(cam)
cam.location = (0.2, -10.5, 3.4)
tgt = bpy.data.objects.new('tgt', None); scene.collection.objects.link(tgt)
tgt.location = (0.4, 1.0, 1.0)
c = cam.constraints.new('TRACK_TO'); c.target = tgt; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'
scene.camera = cam
cam_d.dof.use_dof = True; cam_d.dof.focus_object = tgt; cam_d.dof.aperture_fstop = 5.6

# ---- lights + world
def area(name, loc, size, energy, color='#ffffff', rot=None):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = energy; l.color = srgb(color)[:3]
    o = bpy.data.objects.new(name, l); scene.collection.objects.link(o); o.location = loc
    t = o.constraints.new('TRACK_TO'); t.target = tgt; t.track_axis = 'TRACK_NEGATIVE_Z'; t.up_axis = 'UP_Y'
    return o

world = bpy.data.worlds.new('w'); scene.world = world; world.use_nodes = True
nt = world.node_tree; bg = nt.nodes['Background']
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
    refl = nt.nodes.new('ShaderNodeBackground'); nt.links.new(ramp.outputs[0], refl.inputs['Color']); refl.inputs['Strength'].default_value = 1.0
    camb = nt.nodes.new('ShaderNodeBackground'); camb.inputs['Color'].default_value = cam_col; camb.inputs['Strength'].default_value = cam_str
    lp = nt.nodes.new('ShaderNodeLightPath'); mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs[0])
    nt.links.new(refl.outputs[0], mix.inputs[1]); nt.links.new(camb.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes['World Output'].inputs['Surface'])
g = lambda v: (v, v, v, 1)
if dark:
    studio_world(srgb('#0e1011'), 0.4, [(0.0, g(0.0)), (0.48, g(0.01)), (0.53, g(0.7)), (0.58, g(0.02)), (0.70, g(1.6)), (0.78, g(0.05)), (1.0, g(2.2))])
    area('key', (-6, -6, 9), 4, 1100, '#ffffff')
    area('rim', (2.5, 4.2, 2.6), 1.5, 160, GREEN)    # green rim behind the word
    area('rim2', (-4.5, 5.0, 2.4), 1.5, 140, GREEN)  # green rim behind the logo
    area('fill', (8, -6, 3), 6, 140, '#ffffff')
    glow = mat('glow', GREEN); glow.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = srgb(GREEN)
    glow.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.0
else:
    studio_world(srgb('#eef0f1'), 0.85, [(0.0, g(0.05)), (0.47, g(0.08)), (0.52, g(0.7)), (0.58, g(0.12)), (0.68, g(1.2)), (0.76, g(0.15)), (1.0, g(1.4))])
    area('key', (-6, -7, 10), 3, 1500)
    area('fill', (9, -5, 4), 8, 380)
    area('back', (0, 7, 7), 8, 350)

# ---- render settings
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
scene.view_settings.exposure = -1.05 if not dark else 0.0
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_depth = '16'
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print('RENDERED', out)
