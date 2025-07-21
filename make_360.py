import os
import sys
import subprocess

if len(sys.argv) < 2:
    print("Usage: python make_360.py <fichier.glb>")
    sys.exit(1)

glb_path = sys.argv[1]
glb_dir = os.path.dirname(os.path.abspath(glb_path))
output_dir = os.path.join(glb_dir, '360')
os.makedirs(output_dir, exist_ok=True)

# Chemin vers Blender (modifie si besoin)
BLENDER_PATH = '/Applications/Blender.app/Contents/MacOS/Blender'  # ou '/Applications/Blender.app/Contents/MacOS/Blender'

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

print(f"Terminé. Images compressées dans {output_dir}") 