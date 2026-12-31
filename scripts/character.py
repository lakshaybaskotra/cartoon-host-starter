"""The character. build() makes it once; pose() moves it for one frame.

To make your own: change the shapes and colours in build(). Keep the part names, then every
mood, gesture and walk still works. See references/character-design.md and references/motion.md."""
from math import cos, pi, sin
import bpy

# ---------------------------------------------------------------- expressions
#            lids shut, brow height, brow tilt, smile, mouth width, pupil size, eye size
MOODS = {
    "calm":      (0.22, 0.00,  0.00,  0.35, 1.00, 1.00, 1.00),
    "happy":     (0.08, 0.08, -0.10,  1.00, 1.25, 1.10, 1.00),
    "angry":     (0.34, -0.07, 0.45, -0.70, 1.00, 0.85, 1.00),
    "scared":    (0.00, 0.02, -0.30, -0.50, 0.85, 0.60, 1.15),
    "sad":       (0.42, 0.03, -0.45, -0.90, 0.80, 1.05, 1.00),
    "surprised": (0.00, 0.05,  0.00,  0.05, 0.60, 0.75, 1.18),
    "smug":      (0.48, 0.02,  0.18,  0.70, 0.90, 1.00, 1.00),
    "sleepy":    (0.70, -0.02, -0.12, 0.00, 0.70, 1.00, 1.00),
    "confused":  (0.15, 0.07,  0.00, -0.25, 0.75, 0.95, 1.00),   # one brow goes up, see pose()
}

# ---------------------------------------------------------------- hands
# arm = (forward, out, elbow forward, elbow up, fingers curled 0..1). All angles in radians.
def gesture(name, t, lips):
    """Returns the left arm, the right arm and how far the shoulders are lifted."""
    beat = sin(t * 5.2)
    rest = (0.05 + 0.03 * sin(t * 2), 0.28, 0.25, 0.0, 0.35)
    if name == "wave":      return rest, (0.20, 1.45, 0.0, 1.00 + 0.40 * sin(t * 11), 0.0), 0
    if name == "point_up":  return rest, (0.35, 1.05, 0.0, 1.75 + 0.06 * beat, "point"), 0
    if name == "point_you": return rest, (1.40, 0.10, 0.10 + 0.05 * beat, 0.0, "point"), 0
    if name == "stop":      return rest, (1.45, 0.15, 0.0, 0.0, "palm"), 0
    if name == "shrug":     a = (0.30, 0.70, 0.55, 0.95, 0.0); return a, a, 0.10
    if name == "think":     return (0.55, 0.05, 1.10, 0.0, 0.5), (0.95, 0.05, 1.75 + 0.05 * beat, 0.0, 0.6), 0
    if name == "clap":      c = -0.42 + 0.40 * abs(sin(t * 9)); a = (1.35, c, 0.15, -0.95, 0.1); return a, a, 0
    if name == "cheer":     a = (0.10, 2.45 + 0.15 * sin(t * 10), 0.0, 0.25, 0.0); return a, a, 0.05
    if name == "hips":      a = (-0.10, 0.80, 0.0, -1.45, 0.7); return a, a, 0
    if name == "talk":      # small beats that follow the voice
        k = 0.35 + 0.65 * lips
        return (0.55 + 0.15 * beat * k, 0.40, 0.85 + 0.25 * k, 0.0, 0.15), (0.55 - 0.15 * beat * k, 0.45, 0.85 + 0.30 * k, 0.0, 0.10), 0
    return rest, rest, 0

# ---------------------------------------------------------------- building blocks
def colour(hex_):
    h = hex_.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c) + (1,)

def material(name, hex_, rough=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = colour(hex_)
    b.inputs["Roughness"].default_value = rough
    return m

def ball(name, size, place, mat, parent, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=size, location=place)
    return finish(name, mat, parent, scale)

def stick(name, radius, length, place, mat, parent, turn=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=radius, depth=length, location=place, rotation=turn)
    return finish(name, mat, parent)

def finish(name, mat, parent, scale=(1, 1, 1)):
    o = bpy.context.object
    o.name, o.scale, o.parent = name, scale, parent
    o.data.materials.append(mat)
    for face in o.data.polygons:
        face.use_smooth = True
    return o

def empty(name, place=(0, 0, 0), parent=None):      # an invisible joint: turn it and everything under it follows
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.parent = place, parent
    return o

def eyelid(size, mat, parent):                      # half a ball around the eye. Turning it opens and closes the eye
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=size, location=(0, 0, 0))
    o = finish("lid", mat, parent)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.001], context="VERTS")
    bm.to_mesh(o.data)
    bm.free()
    return o

BODY = dict(centre=0.95, wide=0.78, deep=0.66, tall=1.00)   # the body is one stretched ball

def on_body(x, z, out=0.02):                        # where the front of the body is, so that the face sits on it
    b = BODY
    k = max(0.0, 1 - (x / b["wide"]) ** 2 - ((z - b["centre"]) / b["tall"]) ** 2)
    return -b["deep"] * k ** 0.5 - out

# ---------------------------------------------------------------- the character itself
def build():
    skin, soft = material("skin", "#F58A4B", 0.45), material("soft", "#FFE3C2", 0.6)
    white, black = material("white", "#FFFFFF", 0.2), material("black", "#15151A", 0.2)
    dark, boots = material("dark", "#7A3416", 0.6), material("boots", "#2F7F86", 0.4)
    p = {"root": empty("root")}
    p["hips"] = empty("hips", (0, 0, 0.72), p["root"])
    p["body"] = b = empty("body", parent=p["hips"])
    d = BODY
    ball("body_shape", 1.0, (0, 0, d["centre"]), skin, b, (d["wide"], d["deep"], d["tall"]))
    ball("belly", 0.46, (0, -0.33, 0.48), soft, b, (1, 0.72, 0.85))
    for x, z in ((-0.50, 1.02), (-0.57, 0.90), (0.50, 1.02), (0.57, 0.90)):
        ball("freckle", 0.035, (x, on_body(x, z, 0.0), z), dark, b, (1, 0.5, 1))
    p["antenna"] = empty("antenna", (0, 0, 1.92), b)
    stick("antenna_stick", 0.035, 0.45, (0, 0, 0.20), dark, p["antenna"])
    ball("antenna_tip", 0.12, (0, 0, 0.48), boots, p["antenna"])
    for side in (-1, 1):
        s = str(side)
        # eyes
        e = p["eye" + s] = empty("eye", (side * 0.255, on_body(0.255, 1.40, -0.02), 1.40), b)
        ball("white", 0.225, (0, 0, 0), white, e, (1, 0.75, 1.1))
        p["pupil" + s] = ball("pupil", 0.10, (0, -0.145, 0), black, e, (1, 0.4, 1.1))
        glint = ball("glint", 0.026, (0.035, -0.10, 0.045), white, p["pupil" + s])
        p["lid" + s] = eyelid(0.243, skin, e)
        p["lid" + s].scale = (1, 0.80, 1.08)
        p["brow" + s] = stick("brow", 0.040, 0.32, (0, -0.10, 0.33), dark, e, (0, pi / 2, 0))
        # arms: shoulder, elbow, hand
        a = p["shoulder" + s] = empty("shoulder", (side * 0.70, -0.05, 1.05), b)
        stick("upper_arm", 0.085, 0.42, (0, 0, -0.21), skin, a)
        ball("elbow_ball", 0.086, (0, 0, -0.42), skin, a)
        f = p["elbow" + s] = empty("elbow", (0, 0, -0.42), a)
        stick("forearm", 0.080, 0.40, (0, 0, -0.20), skin, f)
        h = p["hand" + s] = empty("hand", (0, 0, -0.44), f)
        ball("palm", 0.125, (0, 0, -0.03), skin, h, (1, 0.65, 1.1))
        for i in range(3):                                          # three fingers are enough for a cartoon hand
            j = p[f"finger{s}{i}"] = empty("finger", ((i - 1) * 0.075, 0, -0.13), h)
            stick("finger_stick", 0.036, 0.13, (0, 0, -0.06), skin, j)
            ball("finger_tip", 0.038, (0, 0, -0.13), skin, j)
        thumb = empty("thumb", (-side * 0.10, -0.02, -0.02), h)
        thumb.rotation_euler = (0, side * 0.9, 0)
        stick("thumb_stick", 0.038, 0.12, (0, 0, -0.06), skin, thumb)
        ball("thumb_tip", 0.040, (0, 0, -0.12), skin, thumb)
        # legs: hip, knee, foot
        l = p["leg" + s] = empty("leg", (side * 0.28, 0, 0.10), p["hips"])
        stick("thigh", 0.105, 0.36, (0, 0, -0.18), skin, l)
        ball("knee_ball", 0.105, (0, 0, -0.36), skin, l)
        k = p["knee" + s] = empty("knee", (0, 0, -0.36), l)
        stick("shin", 0.095, 0.34, (0, 0, -0.17), skin, k)
        p["foot" + s] = empty("foot", (0, 0, -0.36), k)
        ball("boot", 0.17, (0, -0.08, 0.0), boots, p["foot" + s], (0.95, 1.5, 0.62))
    # the mouth is a flat shape with 24 points: 12 along the top lip, 12 along the bottom lip
    mesh = bpy.data.meshes.new("mouth")
    mesh.from_pydata([(0, 0, 0)] * 24, [], [(i, i + 1, i + 13, i + 12) for i in range(11)])
    mesh.materials.append(material("mouth", "#4A1020", 0.6))
    p["mouth"] = bpy.data.objects.new("mouth", mesh)
    bpy.context.scene.collection.objects.link(p["mouth"])
    p["mouth"].parent = b
    return p

# ---------------------------------------------------------------- movement
def ease(k):                                        # starts slowly, ends slowly. Never move anything in a straight line
    k = min(1.0, max(0.0, k))
    return k * k * (3 - 2 * k)

def mix(a, b, k):
    return a + (b - a) * k

def pose(p, t, length, mood="calm", hands="none", move="none", look="you", lips=0.0):
    """t: seconds since the shot began. length: seconds the shot lasts. lips: 0 closed, 1 wide open.
    mood may be two moods, ["happy", "scared"]: the face changes half way."""
    first, second = (mood, mood) if isinstance(mood, str) else mood
    k = ease((t - length * 0.5) / 0.18)
    lid, brow_up, brow_tilt, smile, width, pupil, eye = (mix(x, y, k) for x, y in zip(MOODS[first], MOODS[second]))
    lid = max(lid, 1 - abs((t % 2.7) - 1.6) / 0.10)             # a short blink every 2.7 seconds
    root, hips, body = p["root"], p["hips"], p["body"]
    left, right, lift = gesture(hands, t, lips)
    x = height = turn = lean = roll = shake = squash = 0.0
    legs = {-1: (0, 0), 1: (0, 0)}

    # ---- the whole body
    if move in ("walk", "walk_in"):
        distance = 3.4
        if move == "walk_in":                                   # comes in from the left, stops and turns to you
            stop = min(1.0, length * 0.6)
            going = 1 - ease((t - stop + 0.15) / 0.25)
            x = -distance * (1 - min(1, t / stop))
        else:                                                   # crosses the picture
            going, x = 1, distance * (t / length - 0.5)
        turn = 1.15 * going                                     # partly from the side, so that the face stays visible
        step = t * 9.5
        for side in (-1, 1):                                    # one leg forward, the other back; the knee bends as it passes
            swing = sin(step + (0 if side == 1 else pi))
            passing = max(0, cos(step + (0 if side == 1 else pi)))
            legs[side] = (0.62 * swing * going, 0.95 * passing * going)
        height = 0.055 * abs(cos(step)) * going - 0.03 * going  # highest when the legs pass each other
        roll = 0.05 * sin(step) * going
        if hands == "none":                                     # arms swing against the legs
            left = (0.55 * sin(step) * going + left[0], 0.22, 0.45, 0.0, 0.4)
            right = (-0.55 * sin(step) * going + right[0], 0.22, 0.45, 0.0, 0.4)
    elif move == "hop":
        beat = (t * 1.9) % 1
        up = sin(pi * beat)
        height, squash = 0.42 * up, 0.10 * (1 - up) ** 3        # squash on the ground, stretch in the air
        for side in (-1, 1):
            legs[side] = (0.35 * up, 0.75 * up)
    elif move == "shake":
        shake = 0.025 * sin(t * 47)
        roll = 0.03 * sin(t * 39)
    elif move == "lean":
        lean = 0.20 * ease(t / 0.35)
    elif move == "jump_back":                                   # a fright: fast away, slow to settle
        k = ease(t / 0.16)
        lean, height = -0.22 * k, 0.30 * sin(pi * min(1, t / 0.30))
    elif move == "nod":
        lean = 0.10 * (0.5 + 0.5 * sin(t * 8))
    elif move == "sway":
        roll = 0.07 * sin(t * 2.6)

    breathe = 0.012 * sin(t * 3)
    root.location, root.rotation_euler = (x + shake, 0, 0), (0, 0, turn)
    hips.location.z = 0.72 + height
    body.rotation_euler = (lean, roll, 0)
    body.scale = (1 + squash - breathe * 0.6,) * 2 + (1 - squash * 1.2 + breathe,)
    p["antenna"].rotation_euler = (0.10 * sin(t * 4.1) - lean * 1.5, 0.14 * sin(t * 3.3 + 1) - roll * 3, 0)   # loose parts follow late
    for side in (-1, 1):
        thigh, knee = legs[side]
        p[f"leg{side}"].rotation_euler.x = -thigh
        p[f"knee{side}"].rotation_euler.x = knee
        p[f"foot{side}"].rotation_euler.x = thigh * 0.6 - knee * 0.5

    # ---- arms and hands. They leave the resting place in the first 0.2 seconds
    start = ease(t / 0.22)
    rest = (0.05, 0.28, 0.25, 0.0, 0.35)
    for side, arm in ((-1, left), (1, right)):
        fingers = arm[4]
        forward, out, bend, up = (mix(r, a, start) for r, a in zip(rest[:4], arm[:4]))
        p[f"shoulder{side}"].location.z = 1.05 + lift * start
        p[f"shoulder{side}"].rotation_euler = (-forward, -side * out, 0)
        p[f"elbow{side}"].rotation_euler = (-bend, -side * up, 0)
        p[f"hand{side}"].rotation_euler = (-1.2 * start if fingers == "palm" else 0, 0, 0)
        for i in range(3):
            index = 0 if side == 1 else 2                       # the finger next to the thumb
            curl = (0.0 if i == index else 1.0) if fingers == "point" else 0.0 if fingers == "palm" else fingers
            p[f"finger{side}{i}"].rotation_euler.x = -1.9 * curl

    # ---- face
    looks = {"you": (0, 0), "left": (-0.075, 0), "right": (0.075, 0), "up": (0, 0.075), "down": (0, -0.075)}
    lx, lz = looks[look]
    lx += 0.012 * sin(t * 1.3)
    for side in (-1, 1):
        p[f"eye{side}"].scale = (eye,) * 3
        p[f"pupil{side}"].location = (lx, -0.145, lz)
        p[f"pupil{side}"].scale = (pupil, 0.4, 1.1 * pupil)
        p[f"lid{side}"].rotation_euler.x = -1.15 + 2.55 * lid
        extra = 0.10 if second == "confused" and side == 1 else 0
        p[f"brow{side}"].location.z = 0.33 + brow_up + extra - 0.05 * lid
        p[f"brow{side}"].rotation_euler = (0, pi / 2 + side * brow_tilt, 0)
    open_ = 0.028 + 0.22 * lips + (0.10 if second == "surprised" and k > 0.5 else 0)
    for i in range(12):
        q = i / 11 * 2 - 1
        curve = 0.075 * smile * (q * q - 0.4)
        round_ = max(0.0, 1 - q * q) ** 0.5
        px = q * 0.21 * width
        for j, z in ((i, 1.02 + curve + open_ * 0.25 * round_), (i + 12, 1.02 + curve - open_ * 0.75 * round_)):
            p["mouth"].data.vertices[j].co = (px, on_body(px, z), z)
    p["mouth"].data.update()
