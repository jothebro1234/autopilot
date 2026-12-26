"""Objects the story talks about. Known items are modelled; anything else becomes a big emoji card (image made beforehand)."""
import bpy, math
from rig import block, mat, hexrgb

BEAN = ["#ef4444", "#f97316", "#facc15", "#22c55e", "#3b82f6", "#a855f7", "#ec4899", "#ffffff"]


def _new(name):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    return o


def _add(kind, parent, loc, color, rough=0.45, **kw):
    getattr(bpy.ops.mesh, f"primitive_{kind}_add")(location=(0, 0, 0), **kw)
    o = bpy.context.object
    o.data.materials.append(mat(color, rough))
    if kind in ("uv_sphere", "cylinder", "torus", "cone"):
        bpy.ops.object.shade_smooth()
    o.parent, o.location = parent, loc
    return o


def bean(p, x, y, z, i):
    o = _add("uv_sphere", p, (x, y, z), BEAN[i % len(BEAN)], 0.2, radius=0.17)
    o.scale = (1, 1, 1.7)
    o.rotation_euler = (i * 1.3, i * 0.7, i * 2.1)
    return o


def gold(c):
    m = mat(c, 0.3, 0.6)
    m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.6
    return m


def jellybean(p):
    for i in range(16):
        bean(p, (i % 5 - 2) * 0.32, ((i * 7) % 3 - 1) * 0.3, 0.2 + (i // 5) * 0.28, i)


def jar(p):
    g = _add("cylinder", p, (0, 0, 0.9), "#dbeafe", 0.05, radius=0.8, depth=1.8)
    m = bpy.data.materials.new("glass"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (0.85, 0.92, 1, 1)
    b.inputs["Alpha"].default_value = 0.25; b.inputs["Roughness"].default_value = 0.05
    g.data.materials[0] = m
    _add("cylinder", p, (0, 0, 1.9), "#dc2626", 0.4, radius=0.85, depth=0.25)
    for i in range(34):
        r = 0.55 * ((i % 4) / 4 + 0.25)
        bean(p, math.cos(i * 2.4) * r, math.sin(i * 2.4) * r, 0.2 + (i / 34) * 1.4, i)


def pizza(p):
    o = _add("cylinder", p, (0, 0, 0.1), "#fbbf24", 0.6, radius=1.1, depth=0.15, vertices=3)
    for i in range(3):
        _add("cylinder", p, (0.2 * i - 0.1, 0.1 * i, 0.2), "#dc2626", 0.5, radius=0.14, depth=0.05)


def donut(p):
    o = _add("torus", p, (0, 0, 0.8), "#f9a8d4", 0.4, major_radius=0.55, minor_radius=0.28)
    o.rotation_euler = (math.radians(70), 0, 0)


def cake(p):
    _add("cylinder", p, (0, 0, 0.35), "#fde68a", 0.6, radius=0.9, depth=0.7)
    _add("cylinder", p, (0, 0, 0.75), "#f472b6", 0.4, radius=0.92, depth=0.18)
    _add("cylinder", p, (0, 0, 1.05), "#60a5fa", 0.4, radius=0.05, depth=0.4)


def money(p):
    for i in range(5):
        o = block("bill", (1.2, 0.6, 0.04), (0, 0, 0.1 + i * 0.06), "#16a34a", p, 0.01); o.rotation_euler = (0, 0, i * 0.2)
    block("band", (0.3, 0.62, 0.33), (0, 0, 0.22), "#fef3c7", p, 0.01)


def coin(p):
    for i in range(7):
        o = _add("cylinder", p, ((i % 3 - 1) * 0.5, (i % 2) * 0.3, 0.1 + (i // 3) * 0.09), "#facc15", 0.3, radius=0.35, depth=0.08)
        o.data.materials[0] = gold("#facc15")


def trophy(p):
    c = _add("cone", p, (0, 0, 1.25), "#facc15", 0.3, radius1=0.25, radius2=0.55, depth=0.8); c.data.materials[0] = gold("#facc15")
    s = _add("cylinder", p, (0, 0, 0.6), "#facc15", 0.3, radius=0.08, depth=0.5); s.data.materials[0] = gold("#facc15")
    block("base", (0.8, 0.8, 0.3), (0, 0, 0.15), "#78350f", p, 0.03)


def crown(p):
    c = _add("cylinder", p, (0, 0, 0.2), "#facc15", 0.3, radius=0.55, depth=0.4, vertices=10); c.data.materials[0] = gold("#facc15")
    for i in range(5):
        k = _add("cone", p, (math.cos(i * 1.26) * 0.5, math.sin(i * 1.26) * 0.5, 0.55), "#facc15", 0.3, radius1=0.13, depth=0.35)
        k.data.materials[0] = gold("#facc15")


def gift(p):
    block("box", (1, 1, 0.9), (0, 0, 0.45), "#ec4899", p, 0.03)
    block("rib1", (1.02, 0.15, 0.92), (0, 0, 0.45), "#facc15", p, 0.01)
    block("rib2", (0.15, 1.02, 0.92), (0, 0, 0.45), "#facc15", p, 0.01)


def clock(p):
    c = _add("cylinder", p, (0, 0, 0.9), "#f8fafc", 0.4, radius=0.8, depth=0.18); c.rotation_euler = (math.radians(90), 0, 0)
    block("hand1", (0.06, 0.04, 0.5), (0, -0.12, 1.1), "#111111", p, 0)
    block("hand2", (0.35, 0.04, 0.06), (0.15, -0.12, 0.9), "#111111", p, 0)


def phone(p):
    block("phone", (0.75, 0.12, 1.4), (0, 0, 0.8), "#111827", p, 0.08)
    s = block("screen", (0.62, 0.02, 1.16), (0, -0.07, 0.8), "#38bdf8", p, 0); s.data.materials[0] = mat("#38bdf8", 0.3, 2)


def book(p):
    block("cover", (1.1, 1.4, 0.25), (0, 0, 0.2), "#7c3aed", p, 0.04)
    block("pages", (1.0, 1.35, 0.2), (0.04, 0, 0.2), "#fefce8", p, 0)


def apple(p):
    _add("uv_sphere", p, (0, 0, 0.45), "#dc2626", 0.4, radius=0.45)
    _add("cylinder", p, (0, 0, 0.95), "#78350f", 0.5, radius=0.04, depth=0.2)


def ball(p):
    _add("uv_sphere", p, (0, 0, 0.6), "#f97316", 0.4, radius=0.6)


def star(p):
    o = _add("cone", p, (0, 0, 0.9), "#facc15", 0.3, radius1=0.7, depth=0.25, vertices=5)
    o.data.materials[0] = mat("#facc15", 0.3, 2.5); o.rotation_euler = (math.radians(90), 0, 0)


def heart(p):
    for x in (-0.25, 0.25):
        s = _add("uv_sphere", p, (x, 0, 1.0), "#ef4444", 0.3, radius=0.35); s.data.materials[0] = mat("#ef4444", 0.3, 1.5)
    c = _add("cone", p, (0, 0, 0.65), "#ef4444", 0.3, radius1=0.6, depth=0.7, vertices=4); c.rotation_euler = (math.radians(180), 0, math.radians(45))
    c.data.materials[0] = mat("#ef4444", 0.3, 1.5)


def burger(p):
    _add("cylinder", p, (0, 0, 0.15), "#d97706", 0.6, radius=0.6, depth=0.25)
    _add("cylinder", p, (0, 0, 0.35), "#7c2d12", 0.6, radius=0.62, depth=0.18)
    _add("cylinder", p, (0, 0, 0.47), "#22c55e", 0.6, radius=0.64, depth=0.05)
    t = _add("uv_sphere", p, (0, 0, 0.5), "#d97706", 0.6, radius=0.6); t.scale = (1, 1, 0.55)


def soda(p):
    _add("cylinder", p, (0, 0, 0.45), "#dc2626", 0.3, radius=0.3, depth=0.9)
    _add("cylinder", p, (0, 0, 0.92), "#d1d5db", 0.2, radius=0.28, depth=0.05)


def key(p):
    t = _add("torus", p, (0, 0, 1.0), "#eab308", 0.3, major_radius=0.25, minor_radius=0.07); t.rotation_euler = (math.radians(90), 0, 0)
    block("shaft", (0.1, 0.08, 0.8), (0, 0, 0.45), "#eab308", p, 0)


def flower(p):
    _add("cylinder", p, (0, 0, 0.5), "#16a34a", 0.6, radius=0.05, depth=1)
    for i in range(6):
        _add("uv_sphere", p, (math.cos(i) * 0.22, math.sin(i) * 0.22, 1.05), "#f472b6", 0.5, radius=0.18)
    _add("uv_sphere", p, (0, 0, 1.08), "#facc15", 0.5, radius=0.14)


def plant(p):
    _add("cylinder", p, (0, 0, 0.25), "#c2410c", 0.7, radius=0.4, depth=0.5)
    for i in range(5):
        l = _add("uv_sphere", p, (math.cos(i * 1.3) * 0.25, math.sin(i * 1.3) * 0.25, 0.75 + i * 0.08), "#22c55e", 0.6, radius=0.3)
        l.scale = (0.6, 0.3, 1.2)


LIB = {"jellybean": jellybean, "bean": jellybean, "candy": jellybean, "jar": jar, "pizza": pizza, "donut": donut, "cake": cake,
       "money": money, "cash": money, "dollar": money, "coin": coin, "gold": coin, "trophy": trophy, "crown": crown,
       "gift": gift, "present": gift, "box": gift, "clock": clock, "phone": phone, "book": book, "apple": apple, "ball": ball,
       "star": star, "heart": heart, "burger": burger, "soda": soda, "can": soda, "key": key, "flower": flower,
       "plant": plant, "leaf": plant}


def kind_of(item):
    item = (item or "").lower()
    best, bi = None, 10 ** 9
    for k in LIB:
        i = item.find(k)
        if 0 <= i < bi:
            best, bi = k, i
    return best


def emoji_card(p, png):
    bpy.ops.mesh.primitive_plane_add(size=1.8, location=(0, 0, 0))
    o = bpy.context.object
    o.parent, o.location, o.rotation_euler = p, (0, 0, 0.9), (math.radians(90), 0, 0)
    m = bpy.data.materials.new("emoji"); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(png, check_existing=True)
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Emission Color"].default_value = (1, 1, 1, 1)
    nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.4
    o.data.materials.append(m)
    return o


def make(name, item, png=None):
    """An empty holding the prop, sized about 1-2 units, standing on z=0."""
    p = _new(name)
    k = kind_of(item)
    if k:
        LIB[k](p)
    elif png and __import__("os").path.exists(png):
        emoji_card(p, png)
    else:
        gift(p)
    p["emoji"] = not k
    return p
