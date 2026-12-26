"""blender -b -P reel.py -- story.json out_dir [w h samples]

Renders a story (the same shot list the writers' room makes) as JPEG frames at 24 fps:
characters act each shot, faces change, props appear, one camera per shot, day/dusk/night lighting.
Axis note: the shot list uses x right, z towards camera (three.js). Blender: x right, -y towards camera, z up."""
import bpy, sys, json, math, pathlib
from mathutils import Vector

HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
import rig, sets, props

argv = sys.argv[sys.argv.index("--") + 1:]
spec = json.loads(pathlib.Path(argv[0]).read_text())
OUT = pathlib.Path(argv[1]); OUT.mkdir(parents=True, exist_ok=True)
W, H, SAMPLES = (int(argv[2]), int(argv[3]), int(argv[4])) if len(argv) >= 5 else (1080, 1920, 16)
FPS = 24
BASE_Z = {"street": 3, "room": -1, "class": -4.8, "party": 1, "woods": 0, "square": -4}
FACES = ["neutral", "talk", "happy", "laugh", "shock", "scared", "sad", "angry", "smug", "blank"]

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.edit.keyframe_new_interpolation_type = "CONSTANT"
rig.render_settings(W, H, samples=SAMPLES)
def use_gpu():
    """Cycles on an NVIDIA GPU (Kaggle T4): OptiX if it works, else CUDA. Returns the backend or None."""
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = backend
            prefs.refresh_devices() if hasattr(prefs, "refresh_devices") else prefs.get_devices()
            devs = [d for d in prefs.devices if d.type == backend]
            if devs:
                for d in prefs.devices:
                    d.use = d.type == backend
                print("GPU", backend, [d.name for d in devs], flush=True)
                return backend
        except Exception as e:
            print("GPU try", backend, e, flush=True)
    return None


if "gpu" in argv and use_gpu():
    argv.append("cpu")
    bpy.context.scene.cycles.device = "GPU"
if "cpu" in argv:
    _sc = bpy.context.scene
    _sc.render.engine = "CYCLES"
    _sc.cycles.device = "GPU" if "gpu" in argv else "CPU"
    _sc.cycles.samples = max(8, SAMPLES)
    _sc.cycles.use_adaptive_sampling = True
    _sc.cycles.use_denoising = True
    try:
        _sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except TypeError:
        pass
    _sc.cycles.max_bounces = 3
    _sc.cycles.diffuse_bounces = 2
    _sc.cycles.glossy_bounces = 1
    _sc.cycles.transmission_bounces = 2
    _sc.render.use_persistent_data = True
rig.world()
SUN = rig.sun()

shots = spec["shots"]
t = 0.0
for s in shots:
    s["t0"] = t
    t += float(s["d"])
TOTAL = t
N = int(math.ceil(TOTAL * FPS))
sets.build(sorted({s.get("set", "street") for s in shots}))

ids = []
for s in shots:
    for a in s.get("actors", []):
        if a["id"] not in ids:
            ids.append(a["id"])
rig.CAST.setdefault("thing", dict(skin="#6b7280", shirt="#4b5563", pants="#374151", hair="#111", style="none"))
ACT = {}
for cid in ids:
    if cid not in rig.CAST:
        continue
    ACT[cid] = rig.character(cid, faces=FACES if cid != "thing" else ("glow",))
    if cid == "thing":
        ACT[cid]["root"].scale = (0.75, 0.75, 1.75)
        ACT[cid]["scale"] = 1.75


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    return a + (b - a) * k


def to_b(x, z, set_name):
    """shot-list coordinates -> Blender world position inside the set"""
    return Vector((sets.ORIGIN.get(set_name, 0) + x, -(z - BASE_Z.get(set_name, 0)), 0))


# ------------------------------------------------------------------ poses (port of the web renderer's act())
def pose(a, sp, lt, D, here, set_name):
    k = 1.0 + (hash(a["id"]) % 7) / 10
    P = dict(rx=0.0, yaw=0.0, by=0.0, bx=0.0, brz=0.0, bry=0.0, bs=(1, 1, 1), tx=0.0, ty=0.0, tz=0.0,
             hx=0.0, hy=0.0, hz=0.0, aL=[0.0, 0.0], aR=[0.0, 0.0], lL=0.0, lR=0.0, expr=sp.get("expr") or "neutral", open=0)
    at = sp.get("at") or [0, 0]
    to = sp.get("to")
    x, z = at
    face = sp.get("face", 0)
    if to:
        p = ease(lt / float(sp.get("dur") or D))
        x, z = lerp(at[0], to[0], p), lerp(at[1], to[1], p)
        if not isinstance(face, str) and sp.get("face") is None:
            face = math.degrees(math.atan2(to[0] - at[0], to[1] - at[1]))
    yaw = math.radians(face) if not isinstance(face, str) else 0.0
    if isinstance(face, str) and face in here:
        o = here[face]["_xz"]
        yaw = math.atan2(o[0] - x, o[1] - z)
    a["_xz"] = (x, z)
    P["pos"], P["yaw"] = to_b(x, z, set_name), yaw
    br = math.sin(lt * 2.2 + k * 3)
    P["tz"] = br * 0.03
    P["aL"] = [0.0, 0.06 + br * 0.02]
    P["aR"] = [0.0, -(0.06 + br * 0.02)]
    kind = sp.get("act") or "idle"
    moving = bool(to) and lt < float(sp.get("dur") or D)
    S = math.sin
    if kind == "idle":
        P["brz"] = S(lt * 1.1 + k) * 0.035; P["hy"] = S(lt * 0.8 + k * 2) * 0.3; P["hx"] = S(lt * 0.6) * 0.05
        P["aR"][0] = -0.15 - max(0, S(lt * 1.4 + k)) * 0.35; P["aL"][0] = -0.1 - max(0, S(lt * 1.2 + 1)) * 0.2
    if kind in ("walk", "run") or moving:
        sp_, amp = (13, 0.9) if kind == "run" else (8, 0.55)
        s = S(lt * sp_)
        P["lL"], P["lR"] = s * amp, -s * amp
        P["aL"][0], P["aR"][0] = -s * amp * 0.9, s * amp * 0.9
        P["by"] = abs(math.cos(lt * sp_)) * (0.3 if kind == "run" else 0.14)
        P["tz_rot"] = S(lt * sp_) * 0.04
        if kind == "run":
            P["tx"] = 0.18
    if kind == "talk":
        P["open"] = 1 if (S(lt * 17) > 0.1 and S(lt * 3.3) > -0.7) else 0
        P["aR"] = [-0.7 - S(lt * 4) * 0.35, -0.25]; P["aL"] = [-0.3 - max(0, S(lt * 2.6)) * 0.6, 0.2]
        P["hx"] = S(lt * 5) * 0.08; P["hy"] = S(lt * 1.7) * 0.12; P["by"] = abs(S(lt * 5)) * 0.04
    if kind == "yell":
        P["open"] = 1; P["expr"] = sp.get("expr") or "angry"
        v = -0.9 + S(lt * 14) * 0.2; P["aL"] = [v, 0.5]; P["aR"] = [v, -0.5]; P["hx"] = -0.08; P["by"] = abs(S(lt * 9)) * 0.1
    if kind == "laugh":
        P["expr"] = sp.get("expr") or "laugh"; b = abs(S(lt * 11)); P["by"] = b * 0.18; P["hx"] = -0.25 - b * 0.1
        P["aL"] = [-0.35, 0.35]; P["aR"] = [-0.35, -0.35]; P["tx"] = -0.08
    if kind == "shock":
        P["expr"] = sp.get("expr") or "shock"; p = ease(lt / 0.25)
        P["by"] = S(min(1, lt / 0.35) * math.pi) * 0.6; P["aL"] = [-2.6 * p, 0.5 * p]; P["aR"] = [-2.6 * p, -0.5 * p]; P["tx"] = -0.15 * p
    if kind == "cry":
        P["expr"] = "sad"; P["hx"] = 0.3; P["hy"] = S(lt * 14) * 0.06; P["by"] = abs(S(lt * 7)) * 0.06
        P["aL"] = [-2.3, -0.45]; P["aR"] = [-2.3, 0.45]
    if kind == "wave":
        P["aR"] = [0.0, -(2.6 + S(lt * 10) * 0.35)]; P["expr"] = sp.get("expr") or "happy"
    if kind == "point":
        P["aR"] = [-1.57, 0.0]; P["hx"] = -0.05
    if kind == "facepalm":
        P["aR"] = [-2.5, 0.5]; P["hx"] = 0.35; P["expr"] = sp.get("expr") or "sad"
    if kind == "shrug":
        p = ease(lt / 0.3); P["aL"] = [-0.5 * p, 0.9 * p]; P["aR"] = [-0.5 * p, -0.9 * p]; P["tz"] += 0.15 * p; P["hz"] = -0.15 * p
        P["expr"] = sp.get("expr") or "smug"
    if kind == "dance":
        b = lt * 8; P["by"] = abs(S(b)) * 0.3; P["bry"] = S(b / 2) * 0.35
        P["aL"] = [0.0, 2.4 - S(b) * 0.4]; P["aR"] = [0.0, -(2.4 + S(b) * 0.4)]; P["lL"], P["lR"] = S(b) * 0.3, -S(b) * 0.3
        P["expr"] = sp.get("expr") or "happy"
    if kind == "sit":
        P["lL"] = P["lR"] = -1.57; P["by"] = -0.9; P["aL"][0] = P["aR"][0] = -0.6
    if kind == "fall":
        p = ease(lt / 0.45); P["rx"] = -1.5 * p; P["by"] = 0.2 * p; P["expr"] = sp.get("expr") or "shock"
    if kind == "stare":
        P["expr"] = sp.get("expr") or "blank"
    if kind == "scared":
        P["expr"] = sp.get("expr") or "scared"; P["bx"] = S(lt * 40) * 0.04
        P["aL"] = [-2.0, -0.6]; P["aR"] = [-2.0, 0.6]; P["hx"] = 0.12; P["tx"] = 0.1
    if kind == "look":
        P["expr"] = sp.get("expr") or "scared"; P["hy"] = S(lt * 2.4) * 0.8; P["bry"] = S(lt * 2.4) * 0.15
    if kind == "creep":
        s2 = S(lt * 3); P["lL"], P["lR"] = s2 * 0.35, -s2 * 0.35; P["aL"][0] = -0.4 + S(lt * 2) * 0.2; P["aR"][0] = -0.5
        P["hz"] = -(S(lt * 1.3) * 0.35); P["tx"] = 0.2
    if kind == "slam":
        p = min(1, lt / 0.18); P["aR"] = [-2.8 + 2.0 * p, 0.0]; P["hx"] = 0.1; P["expr"] = sp.get("expr") or "angry"
    if kind == "jump":
        ph = (lt * 1.6) % 1; j = S(ph * math.pi); P["by"] = j * 1.6; P["aL"] = [0.0, 2.6 * j]; P["aR"] = [0.0, -2.6 * j]
        P["lL"] = P["lR"] = -0.4 * j; P["expr"] = sp.get("expr") or "happy"
    if kind == "spin":
        P["bry"] = lt * 9; P["aL"] = [0.0, 1.5]; P["aR"] = [0.0, -1.5]; P["expr"] = sp.get("expr") or "laugh"
    if kind == "eat":
        c = abs(S(lt * 6)); P["aR"] = [-2.3 - c * 0.3, 0.35]; P["open"] = 1 if c > 0.5 else 0; P["expr"] = sp.get("expr") or "happy"
    if kind == "throw":
        p = min(1, lt / 0.35); P["aR"][0] = -3.0 * p if lt < 0.35 else -3.0 + 4.2 * min(1, (lt - 0.35) / 0.15)
        P["ty"] = -0.4 + 0.8 * min(1, lt / 0.5); P["expr"] = sp.get("expr") or "angry"
    if kind == "panic":
        s3 = S(lt * 22); P["aL"] = [0.0, 2.4 - s3 * 0.6]; P["aR"] = [0.0, -(2.4 - s3 * 0.6)]; P["lL"], P["lR"] = s3 * 0.6, -s3 * 0.6
        P["by"] = abs(s3) * 0.2; P["hy"] = S(lt * 9) * 0.4; P["expr"] = sp.get("expr") or "scared"; P["open"] = 1
    if kind == "celebrate":
        b = abs(S(lt * 7)); P["by"] = b * 0.5; w = S(lt * 14) * 0.3; P["aL"] = [w, 2.8]; P["aR"] = [w, -2.8]
        P["expr"] = sp.get("expr") or "laugh"; P["open"] = 1
    if kind == "sneak":
        s4 = S(lt * 5); P["lL"], P["lR"] = s4 * 0.4, -s4 * 0.4; P["tx"] = 0.35; P["by"] = -0.25
        P["aL"][0] = P["aR"][0] = -0.9; P["hy"] = S(lt * 1.5) * 0.5; P["expr"] = sp.get("expr") or "smug"
    if kind == "hold":
        P["aR"] = [-1.25, 0.0]; P["aL"] = [-1.0, -0.35]; P["hx"] = 0.12; P["expr"] = sp.get("expr") or "happy"
    if kind == "reach":
        P["aR"][0] = -1.5 - S(lt * 3) * 0.15; P["aL"][0] = -1.3; P["tx"] = 0.2; P["expr"] = sp.get("expr") or "shock"
    if sp.get("holding") and kind in ("idle", "talk", "stare", "point", "shrug"):
        P["aR"] = [-1.2, -0.1]
    if sp.get("look") and sp["look"] in here:
        o = here[sp["look"]].get("_xz", (0, 0))
        d = math.atan2(o[0] - x, o[1] - z) - yaw
        d = math.atan2(math.sin(d), math.cos(d))
        P["hy"] = max(-0.9, min(0.9, d))
    if lt < 0.3 and kind not in ("fall", "sit"):
        q = S(lt / 0.3 * math.pi)
        P["bs"] = (1 + 0.05 * q, 1 + 0.05 * q, 1 - 0.07 * q)
    if a["id"] == "thing":
        P["expr"] = "glow"
        P["open"] = 0
    if P["expr"] not in FACES and a["id"] != "thing":
        P["expr"] = "neutral"
    if P["open"] and P["expr"] in ("neutral", "happy", "smug", "blank"):
        P["expr"] = "talk"
    return P


# ------------------------------------------------------------------ keyframes (constant: a key only when a value changes)
_last = {}


def key(obj, path, value, f):
    k = (obj.name, path)
    v = tuple(round(x, 4) for x in value)
    if _last.get(k) == v:
        return
    setattr(obj, path, value)
    obj.keyframe_insert(path, frame=f)
    _last[k] = v


def apply(c, P, f):
    s = c["scale"]
    key(c["root"], "location", tuple(P["pos"]), f)
    key(c["root"], "rotation_euler", (P["rx"], 0.0, P["yaw"]), f)
    key(c["hips"], "location", (P["bx"], 0.0, 2.0 + P["by"] / max(0.5, s)), f)
    key(c["hips"], "rotation_euler", (0.0, -P["brz"], P["bry"]), f)
    key(c["hips"], "scale", P["bs"], f)
    key(c["chest"], "location", (0.0, 0.0, P["tz"]), f)
    key(c["chest"], "rotation_euler", (P["tx"], -P.get("tz_rot", 0.0), P["ty"]), f)
    key(c["neck"], "rotation_euler", (P["hx"], -P["hz"], P["hy"]), f)
    L, R = c["arms"]
    if P["aL"][0] < -2.0 and P["aL"][1] >= 0:        # arms up: keep them outside the head
        P["aL"][1] = max(P["aL"][1], 0.62)
    if P["aR"][0] < -2.0 and P["aR"][1] <= 0:
        P["aR"][1] = min(P["aR"][1], -0.62)
    key(L, "rotation_euler", (P["aL"][0], -P["aL"][1], 0.0), f)
    key(R, "rotation_euler", (P["aR"][0], -P["aR"][1], 0.0), f)
    key(c["legs"][0], "rotation_euler", (P["lL"], 0.0, 0.0), f)
    key(c["legs"][1], "rotation_euler", (P["lR"], 0.0, 0.0), f)
    for e, dec in c["faces"].items():
        on = 1.0 if (e == P["expr"] or len(c["faces"]) == 1) else 0.0
        key(dec, "scale", (on, on, on), f)


def park(c, f):
    key(c["root"], "location", (0.0, 0.0, -500.0), f)


def head_pos(c, P):
    s = c["scale"]
    return Vector((P["pos"].x, P["pos"].y, (4.7 + P["by"]) * s + 0.8))


# ------------------------------------------------------------------ props
PROPS = {}


def shot_props(si, s):
    if si in PROPS:
        return PROPS[si]
    lst = []
    for pi, p in enumerate(s.get("props") or []):
        n = 30 if p.get("where") == "rain" else 9 if p.get("where") == "pile" else 1
        for i in range(n):
            o = props.make(f"p{si}_{pi}_{i}", p.get("item"), p.get("png"))
            o.scale = (0, 0, 0)
            o.keyframe_insert("scale", frame=1)
            lst.append(dict(o=o, p=p, i=i, n=n))
    PROPS[si] = lst
    return lst


def place_props(lst, lt, here_pose, set_name, f):
    if not lst:
        return None
    pts = [P["pos"] for P in here_pose.values()] or [to_b(0, BASE_Z.get(set_name, 0), set_name)]
    c0 = sum(pts, Vector()) / len(pts)
    focus = None
    for o in lst:
        ob, p, i, n = o["o"], o["p"], o["i"], o["n"]
        sz = float(p.get("size") or 1)
        holder = p.get("holder")
        if p.get("where") == "hand" and holder in here_pose and holder in ACT:
            c, P = ACT[holder], here_pose[holder]
            arm = c["arms"][1]
            if ob.parent != arm:
                ob.parent = arm
                ob.matrix_parent_inverse.identity()
            key(ob, "location", (0.0, -0.3, -2.05), f)
            key(ob, "rotation_euler", (-P["aR"][0], P["aR"][1], 0.0), f)
            key(ob, "scale", (sz * 0.7,) * 3, f)
            if focus is None:
                focus = head_pos(c, P) + Vector((0, -1.0, -2.2))
            continue
        w = p.get("where") or "front"
        if w == "rain":
            sp = ((i * 37) % n) / n
            loc = (c0.x + ((i * 53) % 17 - 8) * 0.9, c0.y + ((i * 29) % 9 - 4) * 0.8, 12 - ((lt * 6 + sp * 14) % 14))
            key(ob, "location", loc, f); key(ob, "rotation_euler", (lt * 3 + i, lt * 2 + i, 0.0), f); key(ob, "scale", (sz * 1.1,) * 3, f)
        elif w == "pile":
            key(ob, "location", (c0.x + ((i % 3) - 1) * 1.1, c0.y - 2.2 - (i // 3) * 0.7, 0.0), f)
            key(ob, "rotation_euler", (0.0, 0.0, float(i)), f); key(ob, "scale", (sz,) * 3, f)
        elif w == "giant":
            key(ob, "location", (c0.x, c0.y + 4, 0.0), f); key(ob, "rotation_euler", (0.0, 0.0, math.sin(lt * 0.6) * 0.3), f)
            key(ob, "scale", (sz * 4,) * 3, f)
        elif w == "ground":
            key(ob, "location", (c0.x + float(p.get("x") or 0), c0.y - 2.2, 0.0), f)
            key(ob, "rotation_euler", (0.0, 0.0, lt * 0.4), f); key(ob, "scale", (sz,) * 3, f)
        else:  # front: hero shot floating in front of the group
            key(ob, "location", (c0.x + float(p.get("x") or 0), c0.y - 2.6, 1.6 + math.sin(lt * 2.2) * 0.18), f)
            key(ob, "rotation_euler", (0.0, 0.0, lt * 0.9 if not ob.get("emoji") else 0.0), f)
            key(ob, "scale", (sz * 1.4,) * 3, f)
        if focus is None:
            focus = Vector(ob.location) + Vector((0, 0, 0.9 * ob.scale[0]))
    return focus


def hide_props(si, f):
    for k, lst in PROPS.items():
        if k != si:
            for o in lst:
                key(o["o"], "scale", (0.0, 0.0, 0.0), f)


# ------------------------------------------------------------------ camera
CAM = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
bpy.context.scene.collection.objects.link(CAM)
CAM.data.sensor_fit = "VERTICAL"
bpy.context.scene.camera = CAM


def cam_shot(c, lt, D, here_pose, focus, si):
    on = c.get("on")
    push = 1 - float(c.get("push") or 0.14) * ease(lt / D)
    orbit = math.radians(float(c.get("orbit") or (7 if si % 2 else -7))) * (lt / D)
    typ = c.get("type") or "wide"
    if on == "prop" and focus is not None:
        ang = orbit + math.sin(lt * 0.5) * 0.15
        dist = (9 if typ == "wide" else 5.5) * push
        pos = focus + Vector((math.sin(ang) * dist, -math.cos(ang) * dist, 1.2))
        look = focus.copy()
    elif typ == "ots" and on in here_pose and c.get("from") in here_pose:
        fp, tp = head_pos(ACT[c["from"]], here_pose[c["from"]]), head_pos(ACT[on], here_pose[on])
        d = (tp - fp); d.z = 0; d.normalize()
        side = Vector((-d.y, d.x, 0)) * (c.get("side") or 1)
        pos = fp - d * 5.5 + side * 3.3; pos.z += 1.4
        look = tp.copy(); look.z -= 0.3
    elif on in here_pose and typ != "wide":
        P = here_pose[on]
        hp = head_pos(ACT[on], P)
        ang = P["yaw"] + math.radians(float(c.get("ang") or 0)) + orbit
        cfg = {"close": (6.8, -0.2, -0.6), "medium": (11, -0.8, -1.6), "low": (8, -3.8, 0), "high": (10, 6, -1.6),
               "full": (16, -0.5, -2.6)}.get(typ, (10, -0.6, -1.4))
        dist = cfg[0] * push
        pos = Vector((hp.x + math.sin(ang) * dist, hp.y - math.cos(ang) * dist, hp.z + cfg[1]))
        look = hp.copy(); look.z += cfg[2]
    else:
        pts = [P["pos"] for P in here_pose.values()] or [Vector()]
        c0 = sum(pts, Vector()) / len(pts)
        r = max([2.0] + [(p - c0).length for p in pts])
        ang = math.radians(float(c.get("ang") or 0)) + orbit
        dist = (10 + r * 1.45) * push
        pos = Vector((c0.x + math.sin(ang) * dist, c0.y - math.cos(ang) * dist, float(c.get("h") or 5.0)))
        look = c0.copy(); look.z = 3.2
    sh = math.sin(lt * 43) * 0.06 * float(c.get("shake") or 0)
    pos.x += math.sin(lt * 0.9) * 0.06 + sh
    pos.z += math.sin(lt * 1.3) * 0.04 + sh
    return pos, look


# ------------------------------------------------------------------ lighting per time of day
TOD = {"day": dict(sun=4.0, col="#ffe1b3", top="#7cc4ff", low="#fde7c8", ws=1.0),
       "dusk": dict(sun=2.2, col="#ffb37a", top="#f08a5d", low="#ffd6a5", ws=0.8),
       "night": dict(sun=0.35, col="#8fa8ff", top="#0b1430", low="#1e2a4a", ws=0.25)}
wnt = bpy.context.scene.world.node_tree
ramp = [n for n in wnt.nodes if n.type == "VALTORGB"][0].color_ramp
bg = [n for n in wnt.nodes if n.type == "BACKGROUND"][0]


def light_time(tod, f):
    L = TOD.get(tod, TOD["day"])
    SUN.data.energy = L["sun"]; SUN.data.keyframe_insert("energy", frame=f)
    SUN.data.color = rig.hexrgb(L["col"])[:3]; SUN.data.keyframe_insert("color", frame=f)
    ramp.elements[0].color = rig.hexrgb(L["low"]); ramp.elements[0].keyframe_insert("color", frame=f)
    ramp.elements[1].color = rig.hexrgb(L["top"]); ramp.elements[1].keyframe_insert("color", frame=f)
    bg.inputs["Strength"].default_value = L["ws"]; bg.inputs["Strength"].keyframe_insert("default_value", frame=f)


# ------------------------------------------------------------------ bake every frame
cur_si, cur_tod = -1, None
for fi in range(N):
    f = fi + 1
    tt = fi / FPS
    si = max(i for i, s in enumerate(shots) if tt >= s["t0"] - 1e-6)
    s = shots[si]
    lt, D = tt - s["t0"], float(s["d"])
    set_name = s.get("set") or "street"
    if s.get("time", "day") != cur_tod:
        light_time(s.get("time", "day"), f)
        cur_tod = s.get("time", "day")
    here = {a["id"]: a for a in s.get("actors", []) if a["id"] in ACT}
    held = {p.get("holder") for p in (s.get("props") or []) if p.get("where") == "hand"}
    here_pose = {}
    for cid, a in here.items():
        a["holding"] = cid in held
        here_pose[cid] = pose(a, a, lt, D, here, set_name)
    for cid, c in ACT.items():
        if cid in here_pose:
            apply(c, here_pose[cid], f)
        else:
            park(c, f)
    if si != cur_si:
        hide_props(si, f)
        cur_si = si
    focus = place_props(shot_props(si, s), lt, here_pose, set_name, f)
    cam = dict(s.get("cam") or {"type": "wide"})
    pos, look = cam_shot(cam, lt, D, here_pose, focus, si)
    rot = (look - pos).to_track_quat("-Z", "Y").to_euler()
    if fi % 24 == 0 and "--debug" in sys.argv:
        print("DBG", f, si, cam.get("type"), cam.get("on"), "cam", [round(v, 1) for v in pos], "look", [round(v, 1) for v in look],
              {k: [round(v, 1) for v in P["pos"]] + [round(math.degrees(P["yaw"]))] for k, P in here_pose.items()}, flush=True)
    key(CAM, "location", tuple(pos), f)
    key(CAM, "rotation_euler", tuple(rot), f)
    lens = math.radians(float(cam.get("fov") or 48))
    if _last.get(("camfov",)) != lens:
        CAM.data.angle_y = lens
        CAM.data.keyframe_insert("lens", frame=f)
        _last[("camfov",)] = lens

def all_fcurves():
    for act in bpy.data.actions:
        try:
            yield from act.fcurves
        except AttributeError:
            pass
        for layer in getattr(act, "layers", []):
            for strip in layer.strips:
                for bag in getattr(strip, "channelbags", []):
                    yield from bag.fcurves


for fc in all_fcurves():
    for kp in fc.keyframe_points:
        kp.interpolation = "CONSTANT"

sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, N
if "range" in argv:
    _i = argv.index("range")
    sc.frame_start, sc.frame_end = max(1, int(argv[_i + 1])), min(N, int(argv[_i + 2]))
sc.render.image_settings.file_format = "JPEG"
sc.render.image_settings.quality = 92
sc.render.filepath = str(OUT / "f_")
print(f"REEL frames={N} shots={len(shots)} actors={len(ACT)} size={W}x{H}", flush=True)
if "--frame" in sys.argv:
    sc.frame_set(int(sys.argv[sys.argv.index("--frame") + 1]))
    sc.render.filepath = str(OUT / "still.jpg")
    bpy.ops.render.render(write_still=True)
elif "--probe" in sys.argv:
    exec(open(sys.argv[sys.argv.index("--probe") + 1]).read())
elif "--debug" not in sys.argv:
    bpy.ops.render.render(animation=True)
print("REEL DONE", flush=True)
