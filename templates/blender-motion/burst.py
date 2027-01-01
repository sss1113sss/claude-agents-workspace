"""Товар вылетает из экрана телефона. Настоящая физика, замедление, EEVEE.
blender -b --factory-startup -P burst.py -- --frames 0-149 --scale 100 --out out/burst
"""
import argparse, json, math, random, sys, time
from pathlib import Path
import bpy
from mathutils import Matrix, Vector
R = Path(__file__).resolve().parent
a = argparse.ArgumentParser(); a.add_argument("--frames", default="0-149"); a.add_argument("--scale", type=int, default=100)
a.add_argument("--out", default="out/burst"); a.add_argument("--samples", type=int, default=32); a.add_argument("--sim", action="store_true")
a = a.parse_args(sys.argv[sys.argv.index("--") + 1:])
N, SIM, FPS = 170, 330, 60                      # предметов, кадров физики, кадров физики в секунду
FRUIT = {"food_pomegranate_01": 1.9, "lemon": 2.0, "food_lime_01": 1.9, "food_apple_01": 1.8}
random.seed(7)
S = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
S.render.fps = FPS; S.frame_start, S.frame_end = 1, SIM

def speed(f):                                  # скорость времени: удар, замедление, снова быстро
    s = lambda x: max(0, min(1, x)) ** 2 * (3 - 2 * max(0, min(1, x)))
    return 1 - .82 * (s((f - 30) / 8) - s((f - 84) / 12))
T = [1.0]                                      # кадр ролика -> кадр физики
for f in range(1, 400): T.append(T[-1] + 2 * speed(f))

def mat(name, col, rough=.5, metal=0, emit=0, img=None):
    m = bpy.data.materials.new(name); b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if img:
        t = m.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(R / "assets" / img))
        b.inputs["Base Color"].default_value = (0, 0, 0, 1)
        m.node_tree.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    return m

def rounded(name, w, h, d, r, m):              # скруглённая пластина, стоит на z=0, лицо смотрит в -Y
    v = []
    for cx, cz, s in ((w/2-r, h-r, 0), (-w/2+r, h-r, 90), (-w/2+r, r, 180), (w/2-r, r, 270)):
        v += [(cx + r*math.cos(math.radians(s+i*7.5)), cz + r*math.sin(math.radians(s+i*7.5))) for i in range(13)]
    n = len(v); me = bpy.data.meshes.new(name)
    if d: me.from_pydata([(x, y, z) for y in (-d/2, d/2) for x, z in v], [], [list(range(n)), list(range(2*n-1, n-1, -1))] + [[i, i+n, (i+1) % n+n, (i+1) % n] for i in range(n)])
    else:
        me.from_pydata([(x, 0, z) for x, z in v], [], [list(range(n))]); uv = me.uv_layers.new()
        for l in me.loops: x, z = v[l.vertex_index]; uv.data[l.index].uv = (x/w+.5, z/h)
    me.materials.append(m); o = bpy.data.objects.new(name, me); S.collection.objects.link(o); return o

# студия: пол плавно переходит в стену
teal = mat("wall", (.006, .17, .24), .8); pts = [(-30, 0)] + [(1.6 + 1.6*math.sin(t*math.pi/24), 1.6 - 1.6*math.cos(t*math.pi/24)) for t in range(13)] + [(3.2, 9)]
me = bpy.data.meshes.new("cyc"); me.from_pydata([(x, y, z) for x in (-25, 25) for y, z in pts], [], [[i, i+1, i+1+len(pts), i+len(pts)] for i in range(len(pts)-1)])
me.materials.append(teal); [setattr(p, "use_smooth", True) for p in me.polygons]; cyc = bpy.data.objects.new("cyc", me); S.collection.objects.link(cyc)
W, H, D = .92, 1.92, .10
body = rounded("body", W, H, D, .15, mat("body", (.03, .035, .04), .28, 1)); bv = body.modifiers.new("b", "BEVEL"); bv.width = .02; bv.segments = 4; bv.limit_method = "ANGLE"
scr = [rounded(f"s{i}", W-.06, H-.06, 0, .125, mat(f"s{i}", (0, 0, 0), .12, 0, 1.0, f"screen{i}.png")) for i in (0, 1)]
rig = bpy.data.objects.new("rig", None); S.collection.objects.link(rig)
for o in [body] + scr: o.parent = rig
for o in scr: o.location = (0, -D/2 - .002, .03)

protos = []
for n, k in FRUIT.items():
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(R / "assets" / n / f"{n}.gltf"))
    new = [o for o in bpy.data.objects if o not in before]; ms = [o for o in new if o.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT"); [o.select_set(True) for o in ms]; bpy.context.view_layer.objects.active = ms[0]
    if len(ms) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; m = o.data; m.transform(o.matrix_world)
    lo = Vector(min(v.co[i] for v in m.vertices) for i in range(3)); hi = Vector(max(v.co[i] for v in m.vertices) for i in range(3))
    m.transform(Matrix.Scale(k, 4) @ Matrix.Translation(-(lo + hi) / 2)); protos.append(m)
    print("MODEL", n, [round(x, 3) for x in hi - lo], len(m.polygons), flush=True)
    for x in new:
        if x.name in bpy.data.objects: bpy.data.objects.remove(x)

items, born = [], []
for i in range(N):
    o = bpy.data.objects.new(f"f{i}", protos[i % 4]); S.collection.objects.link(o); o.rotation_mode = "QUATERNION"
    t = 26 + int(120 * (i / N) ** 1.2); items.append(o); born.append(t)

cache = R / "out" / "burst_sim.json"
if a.sim or not cache.exists():
    bpy.ops.rigidbody.world_add(); w = S.rigidbody_world; w.substeps_per_frame = 12; w.solver_iterations = 30; w.point_cache.frame_end = SIM
    w.collection = bpy.data.collections.new("RB")
    def rb(o, typ, shape, **k):
        w.collection.objects.link(o); r = o.rigid_body; r.type = typ; r.collision_shape = shape
        for x, y in k.items(): setattr(r, x, y)
    def wall(n, size, loc):                    # невидимые пол и бортики: держат горку в кадре
        me = bpy.data.meshes.new(n); x, y, z = [c / 2 for c in size]
        me.from_pydata([(i*x, j*y, k*z) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
        o = bpy.data.objects.new(n, me); o.location = loc; S.collection.objects.link(o); rb(o, "PASSIVE", "BOX", friction=.7, restitution=.25); return o
    walls = [wall("floor", (30, 40, 2), (0, -15, -1)), wall("front", (6, .3, .5), (0, -2.15, .25)), wall("left", (.3, 5, .5), (-1.3, -.5, .25)), wall("right", (.3, 5, .5), (1.3, -.5, .25)), wall("back", (6, .3, 6), (0, .55, 3))]
    used = []
    block = bpy.data.objects.new("block", rounded("tmp", W, .55, D, .02, teal).data); S.collection.objects.link(block); rb(block, "PASSIVE", "BOX", friction=.4, restitution=.3)
    for i, o in enumerate(items):
        rb(o, "ACTIVE", "CONVEX_HULL", mass=.3, friction=.8, restitution=.3, linear_damping=.04, angular_damping=.55, collision_margin=.002, use_margin=True)
        t = born[i]
        for _ in range(60):                    # не рождать предмет внутри соседа
            x, z = random.uniform(-.27, .27), random.uniform(.72, 1.62)
            if all(abs(t - u) > 9 or math.hypot(x - p, z - q) > .23 for p, q, u in used): break
        used.append((x, z, t))
        v = Vector((x * 2.4 + random.uniform(-.7, .7), -random.uniform(1.0, 3.6) * (1 - .55 * i / N), random.uniform(.2, 2.4))) / FPS
        o.location = (x, 3 + i * .45, z);  # ждёт за телефоном, никого не задевая
        o.keyframe_insert("location", frame=1); o.keyframe_insert("location", frame=t-6)
        end = Vector((x, -.14, z)); o.location = end - v * 5; o.keyframe_insert("location", frame=t-5); o.location = end; o.keyframe_insert("location", frame=t)
        o.rotation_quaternion = [random.gauss(0, 1) for _ in range(4)]; o.rotation_quaternion.normalize()
        o.rigid_body.kinematic = True; o.rigid_body.keyframe_insert("kinematic", frame=t-1); o.rigid_body.kinematic = False; o.rigid_body.keyframe_insert("kinematic", frame=t)
    rec = []
    for f in range(1, SIM + 1):
        S.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        ms = [o.evaluated_get(dg).matrix_world.copy() for o in items]
        rec.append([[round(c, 5) for c in (*m.translation, *m.to_quaternion())] for m in ms])
    cache.parent.mkdir(exist_ok=True); cache.write_text(json.dumps(rec)); bpy.ops.rigidbody.world_remove()
    end = rec[-1]; print("SIM lowest", round(min(p[2] for p in end), 3), "through floor", sum(p[2] < -.02 for p in end), "spread", round(max(abs(p[0]) for p in end), 2), round(min(p[1] for p in end), 2), flush=True)
    for o in items: o.animation_data_clear()
    for o in walls: bpy.data.objects.remove(o)
    bpy.data.objects.remove(block); bpy.data.objects.remove(bpy.data.objects["tmp"])
rec = json.loads(cache.read_text())
wild = {i for i in range(N) for f in range(born[i], SIM - 1) if math.dist(rec[f][i][:3], rec[f+1][i][:3]) > .2}   # вылетели неправдоподобно быстро: не показываем
print("HIDDEN", len(wild), flush=True)
for i, o in enumerate(items):
    q0 = None
    for f, fr in enumerate(rec, 1):
        if f < born[i] - 5: continue
        q = Vector(fr[i][3:]); q = -q if q0 and q.dot(q0) < 0 else q; q0 = q
        o.location = fr[i][:3]; o.rotation_quaternion = q; o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)

# свет: резкое солнце слева, мягкое небо
wd = S.world or bpy.data.worlds.new("w"); S.world = wd; nt = wd.node_tree; bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(str(R / "assets/neuer_zollhof.hdr")); nt.links.new(env.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = .55
def lamp(n, typ, e, rot, col, **k):
    l = bpy.data.lights.new(n, typ); l.energy = e; l.color = col; o = bpy.data.objects.new(n, l); S.collection.objects.link(o); o.rotation_euler = [math.radians(x) for x in rot]
    for x, y in k.items(): setattr(l, x, y)
    return o
lamp("sun", "SUN", 4.2, (52, 0, -38), (1, .93, .82), angle=math.radians(1.2))
rim = lamp("rim", "AREA", 35, (-60, 0, 160), (.7, .9, 1), size=2); rim.location = (-2.2, 1.8, 3.2)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); S.collection.objects.link(cam); S.camera = cam; cam.data.lens = 42; cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 36
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 1.6
rd = S.render; rd.engine = "BLENDER_EEVEE"; rd.resolution_x, rd.resolution_y, rd.resolution_percentage = 1080, 1920, a.scale
S.eevee.taa_render_samples = a.samples; S.eevee.use_raytracing = True; rd.use_motion_blur = True
S.view_settings.view_transform = "Khronos PBR Neutral"; rd.image_settings.file_format = "JPEG"; rd.image_settings.quality = 95; rd.use_persistent_data = True
lo, hi = map(int, a.frames.split("-")) if "-" in a.frames else (None, None)
frames = range(lo, hi + 1) if lo is not None else [int(x) for x in a.frames.split(",")]
t0 = time.time()
for f in frames:
    t = T[f]; k = f / 149
    S.frame_set(int(t), subframe=t % 1); rd.motion_blur_shutter = speed(f)
    for i, o in enumerate(items): o.hide_render = i in wild or t < born[i] - 3
    press = t >= 14; scr[0].hide_render = press; scr[1].hide_render = not press
    q = max(0, t - 22); kick = math.exp(-q / 34) * math.sin(q / 4.2) * (q > 0); rig.rotation_euler = (-.035 * kick, .012 * kick, 0)
    ang = math.radians(-16 + 26 * k); dist = 3.95 - .45 * k
    cam.location = (dist * math.sin(ang), -dist * math.cos(ang), .55 + .45 * k); d = Vector((0, -.25, .96 - .2 * k)) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler(); cam.data.dof.focus_distance = d.length - .35
    rd.filepath = str(R / a.out / f"{f:04d}.jpg"); bpy.ops.render.render(write_still=True)
print("RENDER", len(frames), "frames", round((time.time() - t0) / len(frames), 2), "s each", flush=True)
