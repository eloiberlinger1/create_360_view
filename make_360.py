import os
import sys
import subprocess
import math
import tempfile

# Import color analysis helpers from sibling module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'get_average_color'))
from analyze_glb_texture import extract_textures_from_glb, calculate_dominant_color, rgb_to_hex
from PIL import Image

if len(sys.argv) < 2:
    print("Usage: python make_360.py <fichier.glb>")
    sys.exit(1)

glb_path = sys.argv[1]
glb_dir = os.path.dirname(os.path.abspath(glb_path))
output_dir = os.path.join(glb_dir, '360')
os.makedirs(output_dir, exist_ok=True)

# Chemin vers Blender (modifie si besoin)
BLENDER_PATH = '/Applications/Blender.app/Contents/MacOS/Blender'

# Générer les images 360 avec Blender
blender_cmd = [
    BLENDER_PATH, '--background', '--python', 'render_blender.py', '--',
    glb_path, output_dir, '36', '512'
]
print(f"Génération des vues 360° dans {output_dir} ...")
subprocess.run(blender_cmd, check=True)

# Compresser les PNG générés (remplacement sur place)
for fname in os.listdir(output_dir):
    if fname.lower().endswith('.png'):
        in_path = os.path.join(output_dir, fname)
        cmd = [
            'pngquant',
            '--quality=0-20',
            '--skip-if-larger',
            '--force',
            '--ext', '.png',
            in_path
        ]
        print(f"Compression de {fname} ...")
        subprocess.run(cmd, check=False)

# Calculer la couleur dominante du fichier GLB
print("Calcul de la couleur dominante du fichier GLB ...")
with tempfile.TemporaryDirectory() as tmp_textures_dir:
    texture_files = extract_textures_from_glb(glb_path, tmp_textures_dir)
    if texture_files:
        dominant_rgb = calculate_dominant_color(texture_files[0])
    else:
        print("Aucune texture trouvée, couleur par défaut utilisée.")
        dominant_rgb = (128, 128, 128)

hex_color = rgb_to_hex(dominant_rgb).lstrip('#')
print(f"Couleur dominante: #{hex_color}")

# Assembler le sprite sheet
png_files = sorted(
    f for f in os.listdir(output_dir) if f.lower().endswith('.png')
)

if png_files:
    sample = Image.open(os.path.join(output_dir, png_files[0]))
    frame_w, frame_h = sample.size
    sample.close()

    cols = math.ceil(math.sqrt(len(png_files)))
    rows = math.ceil(len(png_files) / cols)

    sprite_sheet = Image.new('RGBA', (cols * frame_w, rows * frame_h))

    for idx, fname in enumerate(png_files):
        frame = Image.open(os.path.join(output_dir, fname)).convert('RGBA')
        col = idx % cols
        row = idx // cols
        sprite_sheet.paste(frame, (col * frame_w, row * frame_h))
        frame.close()

    sprite_path = os.path.join(output_dir, f'{hex_color}.png')
    sprite_sheet.save(sprite_path)
    sprite_sheet.close()
    print(f"Sprite sheet créé: {sprite_path}")

    # Supprimer les images sources
    for fname in png_files:
        os.remove(os.path.join(output_dir, fname))
    print(f"{len(png_files)} images sources supprimées.")

print(f"Terminé. Sprite sheet dans {output_dir}")
