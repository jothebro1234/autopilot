"""blender -b -P test_still.py -- out.png : one still of the street with three characters, to check the look."""
import bpy, sys, math, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import rig

out = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "/tmp/still.png"
bpy.ops.wm.read_factory_settings(use_empty=True)
rig.render_settings(540, 960, samples=16)
rig.world()
rig.sun()
rig.street_set()
cast = [("dex", "happy", (-2.4, 1.0)), ("mira", "shock", (0.4, 0.2)), ("gus", "laugh", (3.4, 1.2))]
for cid, face, (x, y) in cast:
    c = rig.character(cid, faces=(face,))
    c["root"].location = (x, y, 0)
    c["root"].rotation_euler = (0, 0, math.radians({-2.4: 15, 0.4: 0, 3.4: -20}[x]))
    if face == "shock":
        for a in c["arms"]:
            a.rotation_euler = (0, math.radians(160 if a.location.x > 0 else -160), 0)
    if face == "happy":
        c["arms"][1].rotation_euler = (0, math.radians(150), 0)
    if face == "laugh":
        c["neck"].rotation_euler = (math.radians(-12), 0, 0)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
bpy.context.scene.collection.objects.link(cam)
cam.data.lens = 32
cam.location = (0.6, -11.5, 4.2)
cam.rotation_euler = (math.radians(82), 0, 0)
bpy.context.scene.camera = cam
bpy.context.scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print("STILL", out)
