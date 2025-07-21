import bpy
import sys
import os
import math
import mathutils

# --- Paramètres depuis la ligne de commande ---
argv = sys.argv
argv = argv[argv.index("--") + 1:] if "--" in argv else []
if len(argv) < 2:
    print("Usage: blender --background --python render_blender.py -- <input.glb> <output_dir> [n_views] [image_size]", file=sys.stderr)
    sys.exit(1)
glb_path = argv[0]
output_dir = argv[1]
n_views = int(argv[2]) if len(argv) > 2 else 36
image_size = int(argv[3]) if len(argv) > 3 else 512

# --- Préparation de la scène ---
# Supprimer tout
bpy.ops.wm.read_factory_settings(use_empty=True)

# Importer le .glb
type = glb_path.split('.')[-1].lower()
if type == 'glb' or type == 'gltf':
    bpy.ops.import_scene.gltf(filepath=glb_path)
else:
    raise ValueError("Format non supporté : " + type)

# Centrer et ajuster le modèle
def get_bounds():
    min_x, min_y, min_z = float('inf'), float('inf'), float('inf')
    max_x, max_y, max_z = float('-inf'), float('-inf'), float('-inf')
    for obj in bpy.context.scene.objects:
        if obj.type == 'MESH':
            for v in obj.bound_box:
                v_world = obj.matrix_world @ mathutils.Vector(v)
                min_x = min(min_x, v_world.x)
                min_y = min(min_y, v_world.y)
                min_z = min(min_z, v_world.z)
                max_x = max(max_x, v_world.x)
                max_y = max(max_y, v_world.y)
                max_z = max(max_z, v_world.z)
    center = ((min_x+max_x)/2, (min_y+max_y)/2, (min_z+max_z)/2)
    size = max(max_x-min_x, max_y-min_y, max_z-min_z)
    return center, size

center, size = get_bounds()

# Ajouter une caméra
cam = bpy.data.cameras.new("Camera")
cam_obj = bpy.data.objects.new("Camera", cam)
bpy.context.collection.objects.link(cam_obj)
bpy.context.scene.camera = cam_obj

# Forcer Eevee Next comme moteur de rendu
bpy.context.scene.render.engine = 'BLENDER_EEVEE_NEXT'
# Activer l'Ambient Occlusion dans Eevee Next
bpy.context.scene.eevee.use_gtao = True
bpy.context.scene.eevee.gtao_distance = 1.0

# Lumière globale : on garde le node World blanc, mais on ne touche plus à light_settings
if bpy.context.scene.world is None:
    bpy.context.scene.world = bpy.data.worlds.new("World")
bpy.context.scene.world.use_nodes = True
bg = bpy.context.scene.world.node_tree.nodes['Background']
bg.inputs[0].default_value = (1, 1, 1, 1)

# Supprimer les lumières existantes
for obj in bpy.context.scene.objects:
    if obj.type == 'LIGHT':
        bpy.data.objects.remove(obj, do_unlink=True)

# Réglages du rendu PNG transparent
bpy.context.scene.render.image_settings.file_format = 'PNG'
bpy.context.scene.render.image_settings.color_mode = 'RGBA'
bpy.context.scene.render.film_transparent = True
bpy.context.scene.render.resolution_x = image_size
bpy.context.scene.render.resolution_y = image_size
bpy.context.scene.render.resolution_percentage = 100
os.makedirs(output_dir, exist_ok=True)

# Rendu 360° plongeant
radius = size * 1.5
plongee_angle = math.radians(30)
plongee_radius = radius
for i in range(n_views):
    angle = 2 * math.pi * i / n_views
    cam_x = center[0] + plongee_radius * math.cos(angle)
    cam_y = center[1] + plongee_radius * math.sin(angle)
    cam_z = center[2] + plongee_radius * math.tan(plongee_angle)
    cam_obj.location = (cam_x, cam_y, cam_z)
    # Regarder le centre
    direction = mathutils.Vector((center[0] - cam_x, center[1] - cam_y, center[2] - cam_z)).normalized()
    rot_quat = direction.to_track_quat('-Z', 'Y')
    cam_obj.rotation_euler = rot_quat.to_euler()
    bpy.context.view_layer.update()
    bpy.context.scene.render.filepath = os.path.join(output_dir, f"view_{i:03d}.png")
    bpy.ops.render.render(write_still=True)

print(f"{n_views} vues plongeantes 360° enregistrées dans {output_dir}") 