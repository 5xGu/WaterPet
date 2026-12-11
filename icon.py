"""Saves the pet's face as an app icon: python icon.py sip-pet.png (or .ico)."""
import sys

from PySide6.QtCore import Qt

import sprites
from pet import sprite_image

if __name__ == "__main__":
    sprite = sprite_image(sprites.DEFAULT, glass=False)
    face = sprite.copy(sprites.LEFT, sprites.TOP, 64, 64)
    if not face.scaled(128, 128, Qt.KeepAspectRatio, Qt.FastTransformation).save(sys.argv[1]):
        sys.exit(f"Could not write {sys.argv[1]}")
