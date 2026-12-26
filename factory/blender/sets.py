"""The places stories happen. Each set is built around its own origin, far apart, so one scene holds them all.
Actors stand around y=0 of a set; the camera usually looks from -y towards +y."""
import bpy, math
from rig import block, mat, hexrgb

ORIGIN = {"street": 0, "room": 300, "class": 600, "square": 900, "woods": 1200, "party": 1500}


def ico(r, loc, color, sub=2):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc)
    o = bpy.context.object
    o.data.materials.append(mat(color, 0.8))
    return o


def cyl(r, h, loc, color, verts=24, rough=0.6):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc)
    o = bpy.context.object
    o.data.materials.append(mat(color, rough))
    bpy.ops.object.shade_smooth()
    return o


def glow(size, loc, color, strength=3.0):
    o = block("glow", size, loc, color, None, 0.02)
    o.data.materials[0] = mat(color, 0.4, strength)
    return o


def tree(x, y, s=1.0, leaf="#3fae49"):
    block("trunk", (0.7 * s, 0.7 * s, 3 * s), (x, y, 1.5 * s), "#7c4a2d", None, 0.05)
    ico(2.1 * s, (x, y, 4.3 * s), leaf)
    ico(1.4 * s, (x + 0.6 * s, y - 0.3 * s, 5.6 * s), "#56c95f")


def street(ox):
    block("ground", (140, 140, 0.2), (ox, 20, -0.1), "#5fb35a", None, 0, 0.9)
    block("road", (140, 9, 0.22), (ox, -7.5, -0.08), "#3b3f46", None, 0, 0.8)
    for i in range(-6, 7):
        block("dash", (2.2, 0.3, 0.02), (ox + i * 6, -7.5, 0.04), "#f5f5f4", None, 0)
    block("walk", (140, 3.4, 0.3), (ox, 0.4, -0.05), "#d6d3d1", None, 0.02, 0.8)
    cols = ["#fde68a", "#bfdbfe", "#fecaca", "#d9f99d", "#e9d5ff", "#fed7aa"]
    roofs = ["#b91c1c", "#1d4ed8", "#065f46", "#7c2d12", "#6d28d9", "#9a3412"]
    for i, x in enumerate((-27, -16, -5, 6, 17, 28)):
        block("house", (8, 7, 6), (ox + x, 9, 3), cols[i], None, 0.08, 0.8)
        bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=6.4, depth=3, location=(ox + x, 9, 7.5))
        r = bpy.context.object; r.rotation_euler = (0, 0, math.radians(45)); r.scale = (1, 0.8, 1); r.data.materials.append(mat(roofs[i], 0.7))
        block("door", (1.6, 0.2, 3), (ox + x, 5.95, 1.5), "#7c4a2d", None, 0.03)
        for wx in (-2.4, 2.4):
            glow((1.6, 0.2, 1.5), (ox + x + wx, 5.95, 4.2), "#fff1c4", 1.2)
        for fx in range(-3, 4):
            block("fence", (0.22, 0.22, 1.2), (ox + x + fx * 1.1, 3.6, 0.6), "#fafaf9", None, 0.03)
        block("rail", (7.2, 0.15, 0.18), (ox + x, 3.6, 0.95), "#fafaf9", None, 0.02)
        block("bush", (1.6, 1.2, 1.2), (ox + x - 3.4, 4.6, 0.6), "#2f7d3a", None, 0.3)
        block("mailpost", (0.25, 0.25, 1.6), (ox + x + 4.6, 3.2, 0.8), "#6b4f3a", None, 0.03)
        block("mailbox", (0.7, 1.1, 0.7), (ox + x + 4.6, 3.2, 1.8), "#3b82f6", None, 0.2)
    for x in (-32, -21.5, -10.5, 0.5, 11.5, 22.5, 33):
        tree(ox + x, 4.8)
    for x in (-12, 14):
        block("pole", (0.25, 0.25, 6), (ox + x, -2.2, 3), "#374151", None, 0.03)
        glow((0.9, 0.9, 0.5), (ox + x, -2.2, 6.1), "#fde68a", 4)
    car = (ox - 9, -6.5)
    block("car", (4.6, 2.2, 1.3), (car[0], car[1], 0.95), "#ef4444", None, 0.35)
    block("cabin", (2.6, 2.0, 1.1), (car[0] - 0.2, car[1], 2.1), "#ef4444", None, 0.3)
    block("glass", (2.62, 2.02, 0.7), (car[0] - 0.2, car[1], 2.15), "#93c5fd", None, 0.25)
    for wx in (-1.5, 1.5):
        for wy in (-1.15, 1.15):
            c = cyl(0.55, 0.4, (car[0] + wx, car[1] + wy, 0.55), "#111827"); c.rotation_euler = (math.radians(90), 0, 0)


def room(ox):
    block("floor", (34, 30, 0.2), (ox, 4, -0.1), "#c08a5a", None, 0, 0.6)
    for i in range(-8, 9):
        block("plank", (0.06, 30, 0.01), (ox + i * 2, 4, 0.01), "#a4744a", None, 0)
    block("wall", (34, 0.4, 14), (ox, 9, 7), "#c7e3c9", None, 0, 0.9)
    block("wallL", (0.4, 30, 14), (ox - 13, 4, 7), "#b8d8bb", None, 0, 0.9)
    glow((7, 0.2, 5), (ox - 2, 8.7, 7.5), "#e0f2fe", 1.5)
    block("frame", (7.4, 0.25, 0.4), (ox - 2, 8.6, 5.0), "#f8fafc", None, 0.03)
    block("bed", (6, 9, 1.6), (ox - 9, 4, 0.8), "#f8fafc", None, 0.2)
    block("blanket", (6.1, 6, 0.5), (ox - 9, 2.6, 1.7), "#3b82f6", None, 0.2)
    block("pillow", (3.6, 1.6, 0.7), (ox - 9, 7.6, 1.9), "#ffffff", None, 0.3)
    block("desk", (5, 2.4, 0.3), (ox + 8, 7, 2.6), "#8b5a2b", None, 0.05)
    for dx in (-2.2, 2.2):
        block("leg", (0.3, 0.3, 2.6), (ox + 8 + dx, 7, 1.3), "#6b4423", None, 0.03)
    block("monitor", (2.6, 0.2, 1.7), (ox + 8, 7.6, 3.8), "#111827", None, 0.08)
    glow((2.3, 0.05, 1.4), (ox + 8, 7.48, 3.8), "#38bdf8", 1.5)
    block("rug", (10, 7, 0.05), (ox, 1, 0.03), "#f87171", None, 0.02)
    block("poster", (3, 0.1, 4), (ox + 5, 8.75, 8.5), "#facc15", None, 0.02)
    block("shelf", (5, 1.2, 0.25), (ox - 8, 8.3, 9), "#8b5a2b", None, 0.03)
    for i, c in enumerate(("#ef4444", "#22c55e", "#a855f7")):
        block("book", (0.5, 0.9, 1.3), (ox - 9.5 + i * 0.7, 8.3, 9.8), c, None, 0.03)
    l = bpy.data.lights.new("lamp", "POINT"); l.energy, l.color = 900, hexrgb("#ffe4b5")[:3]
    o = bpy.data.objects.new("lamp", l); bpy.context.scene.collection.objects.link(o); o.location = (ox, 0, 11)


def classroom(ox):
    block("floor", (40, 30, 0.2), (ox, 4, -0.1), "#d6c3a5", None, 0, 0.7)
    block("wall", (40, 0.4, 14), (ox, 9, 7), "#fef3c7", None, 0, 0.9)
    block("board", (14, 0.3, 5), (ox, 8.7, 6.5), "#14532d", None, 0.05)
    block("chalktray", (14, 0.5, 0.2), (ox, 8.5, 3.9), "#a16207", None, 0.02)
    for x in (-10, -5, 5, 10):
        block("desk", (3.2, 2.2, 0.25), (ox + x, 5, 2.4), "#d97706", None, 0.05)
        block("deskleg", (0.25, 0.25, 2.4), (ox + x, 5, 1.2), "#4b5563", None, 0.02)
        block("chair", (1.8, 1.8, 0.2), (ox + x, 6.5, 1.5), "#2563eb", None, 0.05)
    block("teacherdesk", (6, 3, 2.6), (ox + 12, 6.5, 1.3), "#92400e", None, 0.05)
    glow((5, 0.2, 4), (ox - 14, 8.7, 7), "#e0f2fe", 1.2)
    block("clock", (1.4, 0.15, 1.4), (ox + 8, 8.75, 10), "#f8fafc", None, 0.6)
    l = bpy.data.lights.new("lamp", "AREA"); l.energy, l.size = 2500, 12
    o = bpy.data.objects.new("lamp", l); bpy.context.scene.collection.objects.link(o); o.location = (ox, 0, 13)


def square(ox):
    block("plaza", (120, 120, 0.2), (ox, 20, -0.1), "#cbd5e1", None, 0, 0.8)
    for i in range(-10, 11):
        block("line", (0.08, 60, 0.01), (ox + i * 3, 10, 0.01), "#94a3b8", None, 0)
    cyl(3.4, 1.2, (ox, 9, 0.6), "#e2e8f0")
    cyl(2.9, 0.4, (ox, 9, 1.25), "#60a5fa", rough=0.1)
    block("plinth", (2.2, 2.2, 3), (ox, 9, 2.5), "#9ca3af", None, 0.05)
    block("statue", (1.2, 1, 3.2), (ox, 9, 5.6), "#a8a29e", None, 0.2)
    block("statuehead", (1.0, 1.0, 1.0), (ox, 9, 7.8), "#a8a29e", None, 0.3)
    shops = [("#fca5a5", "#b91c1c"), ("#fde68a", "#a16207"), ("#a7f3d0", "#047857"), ("#c4b5fd", "#6d28d9")]
    for i, x in enumerate((-21, -7, 7, 21)):
        block("shop", (12, 6, 9), (ox + x, 19, 4.5), shops[i][0], None, 0.05, 0.8)
        block("awning", (12.4, 2.4, 0.4), (ox + x, 15.6, 5.2), shops[i][1], None, 0.1)
        glow((6, 0.2, 3), (ox + x, 15.9, 2.6), "#fff7d6", 1.3)
    for x in (-11, 11):
        block("lamppost", (0.3, 0.3, 7), (ox + x, 3, 3.5), "#1f2937", None, 0.03)
        glow((1, 1, 0.8), (ox + x, 3, 7.3), "#fde68a", 5)
        block("bench", (4, 1.2, 0.3), (ox + x * 0.6, 4.5, 1.1), "#7c4a2d", None, 0.05)
    for x in (-30, 30):
        tree(ox + x, 8, 1.2)


def woods(ox):
    block("ground", (140, 140, 0.2), (ox, 20, -0.1), "#3f6b35", None, 0, 0.95)
    block("path", (6, 60, 0.05), (ox, 10, 0.02), "#7c5a3a", None, 0.02, 0.95)
    import random
    rnd = random.Random(7)
    for _ in range(46):
        x, y = rnd.uniform(-34, 34), rnd.uniform(4, 40)
        if abs(x) < 4.5:
            continue
        tree(ox + x, y, rnd.uniform(1.1, 1.8), rnd.choice(["#2f6b2f", "#3a7d3a", "#285c28"]))
    for _ in range(12):
        ico(rnd.uniform(0.4, 1.0), (ox + rnd.uniform(-20, 20), rnd.uniform(-4, 6), 0.3), "#6b7280", 1)
    l = bpy.data.lights.new("moon", "POINT"); l.energy, l.color = 600, hexrgb("#a5b4fc")[:3]
    o = bpy.data.objects.new("moonfill", l); bpy.context.scene.collection.objects.link(o); o.location = (ox, -6, 9)


def party(ox):
    block("floor", (40, 30, 0.2), (ox, 4, -0.1), "#1e1b4b", None, 0, 0.3)
    for i in range(-6, 7):
        for j in range(0, 6):
            c = ["#ec4899", "#8b5cf6", "#06b6d4", "#facc15"][(i + j) % 4]
            glow((2.8, 2.8, 0.05), (ox + i * 3, j * 3 - 3, 0.02), c, 0.6)
    block("wall", (40, 0.4, 14), (ox, 11, 7), "#312e81", None, 0, 0.9)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1.2, location=(ox, 3, 11))
    b = bpy.context.object; b.data.materials.append(mat("#e5e7eb", 0.05)); bpy.ops.object.shade_smooth()
    for i, c in enumerate(("#ec4899", "#22d3ee", "#a3e635")):
        l = bpy.data.lights.new(f"spot{i}", "SPOT"); l.energy, l.color, l.spot_size = 3000, hexrgb(c)[:3], math.radians(35)
        o = bpy.data.objects.new(f"spot{i}", l); bpy.context.scene.collection.objects.link(o)
        o.location = (ox - 10 + i * 10, -4, 12); o.rotation_euler = (math.radians(30), 0, 0)
    block("table", (6, 2.5, 0.3), (ox + 10, 8, 2.6), "#f8fafc", None, 0.05)
    cyl(1.2, 0.8, (ox + 10, 8, 3.2), "#f9a8d4")
    for x in (-14, -9, 9, 14):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.8, location=(ox + x, 9, 8))
        bl = bpy.context.object; bl.data.materials.append(mat(["#ef4444", "#3b82f6", "#facc15", "#22c55e"][x % 4], 0.3))


BUILD = {"street": street, "room": room, "class": classroom, "square": square, "woods": woods, "party": party}


def build(names):
    for n in names:
        BUILD.get(n, street)(ORIGIN.get(n, 0))
