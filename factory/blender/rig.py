"""Roblox-style (R6 proportions) characters, faces, sets and lights for Blender, built entirely from code.
Shared by the test still and the full reel renderer. No downloaded assets needed."""
import bpy, math, os, pathlib
from mathutils import Vector

HERE = pathlib.Path(__file__).parent
FACES = HERE / "faces"

# cast: skin, shirt, pants, hair colour, hair style
CAST = {
    "dex":  dict(skin="#f5cd8f", shirt="#ff7a1a", pants="#1f2a44", hair="#1b1b1b", style="spiky", kid=True),
    "mira": dict(skin="#8d5524", shirt="#8b5cf6", pants="#1e293b", hair="#2b1a10", style="ponytail", kid=True),
    "kai":  dict(skin="#6b3e26", shirt="#38bdf8", pants="#111827", hair="#0f0f0f", style="curly", kid=True),
    "gus":  dict(skin="#f1c27d", shirt="#22c55e", pants="#374151", hair="#c2410c", style="cap", big=True),
    "nana": dict(skin="#f3d6b5", shirt="#f472b6", pants="#4b5563", hair="#e5e7eb", style="bun"),
    "boss": dict(skin="#e0ac69", shirt="#111827", pants="#111827", hair="#6b7280", style="neat", tie=True),
    "mom":  dict(skin="#f5cd8f", shirt="#ef4444", pants="#1f2937", hair="#7c2d12", style="long"),
    "dad":  dict(skin="#d4a373", shirt="#2563eb", pants="#3f3f46", hair="#3f2a1d", style="swoop"),
}


def hexrgb(h, a=1.0):
    h = h.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (*lin, a)


_mats = {}


def mat(color, rough=0.55, emit=0.0):
    key = (color, rough, emit)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(f"m{len(_mats)}")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = hexrgb(color)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = hexrgb(color)
        b.inputs["Emission Strength"].default_value = emit
    _mats[key] = m
    return m


def block(name, size, loc, color, parent=None, bevel=0.12, rough=0.55):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        m = o.modifiers.new("bevel", "BEVEL")
        m.width, m.segments, m.limit_method = bevel, 3, "ANGLE"
    o.data.materials.append(mat(color, rough))
    for p in o.data.polygons:
        p.use_smooth = True
    if parent:
        o.parent = parent
    o.location = loc
    return o


def empty(name, loc, parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o.parent, o.location = parent, loc
    return o


def face_material(expr):
    name = f"face_{expr}"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.blend_method = "BLEND" if hasattr(m, "blend_method") else None
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    img = bpy.data.images.load(str(FACES / f"{expr}.png"), check_existing=True)
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.6
    return m


def hair(style, head, color):
    c = color
    if style == "spiky":
        block("h", (1.36, 1.36, 0.42), (0, 0.02, 0.62), c, head, 0.16)
        block("hb", (1.36, 0.5, 1.0), (0, 0.45, 0.2), c, head, 0.16)
        for x in (-0.48, -0.16, 0.16, 0.48):
            for y in (-0.35, 0.15):
                bpy.ops.mesh.primitive_cone_add(radius1=0.24, depth=0.62, location=(0, 0, 0))
                s = bpy.context.object; s.parent = head; s.location = (x, y, 1.0); s.rotation_euler = (-0.35 if y < 0 else 0.3, x * 0.6, 0)
                s.data.materials.append(mat(c))
    elif style == "ponytail":
        block("h", (1.36, 1.38, 0.5), (0, 0.04, 0.6), c, head, 0.2); block("hb", (1.36, 0.5, 1.1), (0, 0.45, 0.15), c, head, 0.16)
        block("tail", (0.45, 0.45, 1.1), (0, 0.78, 0.15), c, head, 0.18)
    elif style == "curly":
        for x in (-0.42, 0, 0.42):
            for y in (-0.35, 0.05, 0.42):
                bpy.ops.mesh.primitive_uv_sphere_add(radius=0.33, location=(0, 0, 0))
                s = bpy.context.object; s.parent = head; s.location = (x, y, 0.82); s.data.materials.append(mat(c))
                bpy.ops.object.shade_smooth()
    elif style == "cap":
        block("cap", (1.38, 1.38, 0.5), (0, 0, 0.66), c, head, 0.22)
        block("brim", (1.2, 0.7, 0.1), (0, -0.85, 0.6), c, head, 0.04)
    elif style == "bun":
        block("h", (1.34, 1.34, 0.42), (0, 0.03, 0.6), c, head, 0.2)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.38, location=(0, 0, 0))
        s = bpy.context.object; s.parent = head; s.location = (0, 0.2, 1.15); s.data.materials.append(mat(c)); bpy.ops.object.shade_smooth()
    elif style == "long":
        block("h", (1.38, 1.38, 0.5), (0, 0.03, 0.6), c, head, 0.2)
        block("back", (1.34, 0.4, 1.6), (0, 0.55, 0.0), c, head, 0.15)
    elif style in ("neat", "swoop"):
        block("h", (1.34, 1.34, 0.42), (0, 0.03, 0.6), c, head, 0.2); block("hb", (1.34, 0.45, 0.8), (0, 0.45, 0.3), c, head, 0.16)
        if style == "swoop":
            block("swoop", (0.9, 0.5, 0.3), (0.2, -0.45, 0.82), c, head, 0.12)


def character(cid, faces=("neutral",)):
    """R6 proportions in Roblox studs scaled to metres-ish: torso 2x1x2, limbs 1x1x2, head ~1.25."""
    s = CAST[cid]
    k = 1.15 if s.get("big") else 1.0
    root = empty(cid, (0, 0, 0))
    hips = empty(cid + "_hips", (0, 0, 2.0), root)
    chest = empty(cid + "_chest", (0, 0, 0), hips)
    torso = block(cid + "_torso", (2 * k, 1, 2), (0, 0, 1.0), s["shirt"], chest, 0.1)
    if s.get("tie"):
        block("tie", (0.3, 0.06, 1.3), (0, -0.52, 1.0), "#dc2626", chest, 0.02)
    legs, arms = [], []
    for side in (-1, 1):
        hip = empty(f"{cid}_leg{side}", (0.5 * side * k, 0, 0), hips)
        block("leg", (0.96 * k, 0.96, 2), (0, 0, -1.0), s["pants"], hip, 0.1)
        legs.append(hip)
        sh = empty(f"{cid}_arm{side}", ((1.5 * k) * side, 0, 1.85), chest)
        block("arm", (0.94, 0.94, 2), (0, 0, -0.85), s["shirt"], sh, 0.12)
        block("hand", (0.9, 0.9, 0.45), (0, 0, -1.72), s["skin"], sh, 0.14)
        arms.append(sh)
    neck = empty(cid + "_neck", (0, 0, 2.0), chest)
    head = block(cid + "_head", (1.25, 1.25, 1.25), (0, 0, 0.72), s["skin"], neck, 0.34)
    # face decal: a plane just in front of the head, one material per expression (swapped by keyframed visibility)
    decals = {}
    for e in faces:
        bpy.ops.mesh.primitive_plane_add(size=1.22, location=(0, 0, 0))
        f = bpy.context.object
        f.name = f"{cid}_face_{e}"
        f.parent = head
        f.location = (0, -0.632, -0.04)
        f.rotation_euler = (math.radians(90), 0, 0)
        f.data.materials.append(face_material(e))
        decals[e] = f
    hair(s["style"], head, s["hair"])
    light = bpy.data.lights.new(cid + "_key", "AREA")
    light.energy, light.size, light.color = 180, 2.5, hexrgb("#ffd9a8")[:3]
    lo = bpy.data.objects.new(cid + "_key", light)
    bpy.context.scene.collection.objects.link(lo)
    lo.parent = root
    lo.location = (1.5, -4.5, 5.5)
    lo.rotation_euler = (math.radians(55), 0, math.radians(15))
    if s.get("kid"):
        root.scale = (0.82, 0.82, 0.82)
    return dict(id=cid, root=root, hips=hips, chest=chest, neck=neck, scale=(0.82 if s.get("kid") else 1.0), head=head, legs=legs, arms=arms, faces=decals, light=lo)


def world(sky_top="#7cc4ff", sky_low="#fde7c8", strength=1.0):
    w = bpy.context.scene.world or bpy.data.worlds.new("w")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = hexrgb(sky_low)
    ramp.color_ramp.elements[1].color = hexrgb(sky_top)
    ramp.color_ramp.elements[1].position = 0.45
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    nt.links.new(bg.outputs[0], out.inputs[0])


def sun(color="#ffe1b3", energy=4.0, angle=(50, 10, 35)):
    l = bpy.data.lights.new("sun", "SUN")
    l.energy, l.color, l.angle = energy, hexrgb(color)[:3], math.radians(3)
    o = bpy.data.objects.new("sun", l)
    bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = tuple(math.radians(a) for a in angle)
    return o


def street_set():
    block("ground", (120, 120, 0.2), (0, 0, -0.1), "#5fb35a", None, 0, 0.9)
    block("road", (120, 9, 0.22), (0, -7, -0.08), "#3b3f46", None, 0, 0.8)
    block("walk", (120, 3, 0.3), (0, 0.5, -0.05), "#d6d3d1", None, 0.02, 0.8)
    for i, x in enumerate((-16, -5, 6, 17)):
        col = ["#fde68a", "#bfdbfe", "#fecaca", "#d9f99d"][i]
        roof = ["#b91c1c", "#1d4ed8", "#065f46", "#7c2d12"][i]
        block("house", (8, 7, 6), (x, 9, 3), col, None, 0.08, 0.8)
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=6.4, depth=3, location=(x, 9, 7.5))
        r = bpy.context.object; r.rotation_euler = (0, 0, math.radians(45)); r.scale = (1, 0.8, 1); r.data.materials.append(mat(roof, 0.7))
        block("door", (1.6, 0.2, 3), (x, 5.95, 1.5), "#7c4a2d", None, 0.03)
        for wx in (-2.4, 2.4):
            block("win", (1.6, 0.2, 1.5), (x + wx, 5.95, 4.2), "#fff7d6", None, 0.03)
        for fx in range(-3, 4):
            block("fence", (0.22, 0.22, 1.2), (x + fx * 1.1, 3.6, 0.6), "#fafaf9", None, 0.03)
        block("rail", (7.2, 0.15, 0.18), (x, 3.6, 0.95), "#fafaf9", None, 0.02)
    for x in (-21, -10.5, 0.5, 11.5, 22):
        block("trunk", (0.7, 0.7, 3), (x, 4.8, 1.5), "#7c4a2d", None, 0.05)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=2.1, location=(x, 4.8, 4.4))
        t = bpy.context.object; t.data.materials.append(mat("#3fae49", 0.8))


def render_settings(w=1080, h=1920, fps=24, samples=16):
    sc = bpy.context.scene
    for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            sc.render.engine = eng
            break
        except TypeError:
            continue
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    sc.render.fps = fps
    try:
        sc.eevee.taa_render_samples = samples
    except AttributeError:
        pass
    for attr, val in (("use_raytracing", True), ("use_shadows", True), ("use_gtao", True)):
        try:
            setattr(sc.eevee, attr, val)
        except AttributeError:
            pass
    sc.view_settings.view_transform = "AgX" if "AgX" in [v.identifier for v in sc.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"
    try:
        sc.view_settings.look = "AgX - Punchy"
    except TypeError:
        pass
