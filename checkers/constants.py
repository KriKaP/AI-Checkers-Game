from pathlib import Path
import pygame

WIDTH , HEIGHT = 800 , 800
ROWS , COLS = 8 , 8
SQUARE_SIZE = WIDTH//COLS

#rgb
# constants.py
RED = (61, 43, 31)
WHITE = (255, 255, 255)
BLACK = (255 , 228 , 196)
BLUE = (0 , 0 , 255)
GREY = (128 , 128 , 128)
EMPTY = None

_ASSETS_DIR = Path(__file__).resolve().parent.parent / 'assets'
CROWN = pygame.transform.scale(pygame.image.load(str(_ASSETS_DIR / 'crown.png')), (45, 25))
