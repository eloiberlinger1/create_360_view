# Génération et compression de vues 360° pour fichiers .glb

Ce projet permet de générer automatiquement des images 360° en plongée d'un modèle 3D au format `.glb`, puis de compresser ces images pour un usage web ou mobile.

## Prérequis

- **Blender** (version 3.x ou 4.x, testé avec 4.5+)
    - Le binaire Blender doit être accessible (modifiez la variable `BLENDER_PATH` dans `make_360.py` si besoin)
- **Python 3**
- **pngquant** (pour la compression PNG)
    - Installez-le via Homebrew :
      ```bash
      brew install pngquant
      ```
- **Les dépendances Python** :
    - (Pour le script Blender) : `mathutils` est inclus avec Blender

## Fichiers principaux

- `make_360.py` : script principal à lancer
- `render_blender.py` : script appelé par Blender pour générer les images

## Utilisation

1. Placez votre fichier `.glb` dans le dossier de votre choix.
2. Exécutez la commande suivante :
   ```bash
   python make_360.py chemin/vers/mon_fichier.glb
   ```
3. Le script va :
    - Créer un dossier `360` à côté du fichier `.glb`
    - Générer 36 images PNG (vues 360° plongeantes, fond transparent) dans ce dossier grâce à Blender
    - Compresser chaque image PNG sur place avec `pngquant` (qualité 0-20, ne remplace que si le fichier est plus petit)

## Personnalisation

- **Chemin de Blender** :
    - Modifiez la variable `BLENDER_PATH` dans `make_360.py` si Blender n'est pas dans votre PATH.
- **Nombre de vues ou taille des images** :
    - Modifiez les arguments passés à Blender dans `make_360.py` (par défaut : 36 vues, 512x512 px)

## Résultat

- Les images compressées se trouvent dans le dossier `360` à côté de votre fichier `.glb`.
- Chaque image est nommée `view_XXX.png` (XXX = numéro de la vue).
- Toutes les images sont en plongée (caméra inclinée à 45° vers le centre du modèle).

## Exemple de workflow

```bash
python make_360.py mon_modele.glb
# => Génère les images dans ./360/view_000.png, view_001.png, ...
```

## Dépendances externes

- [Blender](https://www.blender.org/download/)
- [pngquant](https://pngquant.org/)

## Remarques

- Si vous avez plusieurs fichiers `.glb`, lancez le script pour chacun.
- Si vous souhaitez d'autres angles, une autre qualité, ou automatiser pour plusieurs modèles, adaptez le script selon vos besoins.

---

**Auteur :** Script généré avec l'aide de l'IA (GPT-4) 