"""Draw the pictures. --preview draws three small pictures a shot. Stopped renders continue where they were."""
import json, os, sys
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import character

folder, preview = sys.argv[1], "--preview" in sys.argv
story, timing = json.load(open(folder + "/story.json")), json.load(open(folder + "/timing.json"))
CAMERAS = {"wide": ((0, -9.4, 2.0), 1.45), "medium": ((0, -7.0, 2.2), 1.70), "close": ((0, -4.4, 2.3), 2.05), "low": ((0.7, -6.6, 0.4), 1.6)}   # place, height looked at

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.world = bpy.data.worlds.new("world")
scene.world.use_nodes = True
sky = scene.world.node_tree.nodes["Background"]
sky.inputs[1].default_value = 0.55
host = character.build()

wall = character.material("wall", "#2B3A67", 0.9)
paint = wall.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
for size, place, turn in ((40, (0, 0, 0), (0, 0, 0)), (40, (0, 7, 0), (1.5708, 0, 0))):
    bpy.ops.mesh.primitive_plane_add(size=size, location=place, rotation=turn)
    bpy.context.object.data.materials.append(wall)

def lamp(place, power, size, tint):
    data = bpy.data.lights.new("lamp", "AREA")
    data.energy, data.size, data.color = power, size, tint
    o = bpy.data.objects.new("lamp", data)
    scene.collection.objects.link(o)
    o.location = place
    o.rotation_euler = (Vector((0, 0, 1)) - Vector(place)).to_track_quat("-Z", "Y").to_euler()
lamp((-4, -5, 6), 700, 3, (1.0, 0.92, 0.80))      # warm main light
lamp((5, -4, 3), 220, 4, (0.70, 0.82, 1.0))       # cool light in the shadows
lamp((3, 3, 5.5), 260, 2.5, (1, 1, 1))              # light on the edges from behind

camera = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
scene.collection.objects.link(camera)
scene.camera = camera
camera.data.lens = 40

r = scene.render
r.engine, r.fps = "CYCLES", timing["fps"]
big = "--big" in sys.argv                               # sharper, but about twice as slow
r.resolution_x, r.resolution_y = (720, 1280) if big else (540, 960)
r.resolution_percentage = 60 if preview else 100
r.image_settings.file_format = "JPEG"
r.image_settings.quality = 93
scene.cycles.device = "CPU"
scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.max_bounces = 6, True, 2
scene.cycles.use_light_tree = False                    # quicker with only a few lamps
r.use_persistent_data = True
scene.view_settings.view_transform = "Standard"

def draw(shot_no, frame, path):
    line, shot = story["lines"][shot_no], timing["shots"][shot_no]
    t = frame / timing["fps"]
    k = int((t - shot["voice_at"]) * timing["fps"])
    lips = shot["lips"][k] if 0 <= k < len(shot["lips"]) else 0
    character.pose(host, t, shot["frames"] / timing["fps"], line.get("mood", "calm"), line.get("hands", "none"),
                   line.get("move", "none"), line.get("look", "you"), lips)
    tint = character.colour(line.get("background", story.get("background", "#2B3A67")))
    paint.default_value = sky.inputs[0].default_value = tint
    place, height = CAMERAS[line.get("camera", "wide")]
    near = 1 - 0.06 * frame / shot["frames"]              # a slow push in keeps a still shot alive
    camera.location = (place[0], place[1] * near, place[2])
    camera.rotation_euler = (Vector((0, 0, height)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    r.filepath = os.path.abspath(path + ".part.jpg")
    bpy.ops.render.render(write_still=True)
    os.replace(path + ".part.jpg", path)

out = folder + ("/preview" if preview else "/frames")
os.makedirs(out, exist_ok=True)
number = 0
for s, shot in enumerate(timing["shots"]):
    if preview:                                           # an early, a middle and a late moment
        for name, part in (("a", 0.2), ("b", 0.45), ("c", 0.8)):
            draw(s, int(shot["frames"] * part), f"{out}/shot{s}{name}.jpg")
    else:
        for f in range(shot["frames"]):
            path = f"{out}/{number:05d}.jpg"
            if not os.path.exists(path):
                draw(s, f, path)
            number += 1
    print(f"shot {s + 1} of {len(timing['shots'])} done", flush=True)
