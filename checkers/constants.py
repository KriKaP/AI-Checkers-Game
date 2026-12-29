from pathlib import Path
import pygame

WIDTH, HEIGHT = 800, 800
ROWS, COLS = 8, 8
SQUARE_SIZE = WIDTH // COLS

# RGB color palette
RED = (61, 43, 31)          # Human player pieces (dark espresso)
WHITE = (255, 255, 255)     # AI player pieces (white)
BLACK = (255, 228, 196)     # Light board squares (bisque)
LIGHT_SQUARE = BLACK
DARK_SQUARE = (165, 118, 78)  # Dark board squares (warm oak, high contrast for both piece colors)
BLUE = (30, 120, 220)       # Valid move indicator
GREY = (128, 128, 128)
HIGHLIGHT = (255, 215, 0)   # Selected / mandatory-capture ring
PIECE_OUTLINE_LIGHT = (235, 218, 195)
PIECE_OUTLINE_DARK = (40, 28, 20)
EMPTY = None

ASSETS_DIR = Path(__file__).resolve().parent.parent / 'assets'
CROWN = pygame.transform.scale(pygame.image.load(str(ASSETS_DIR / 'crown.png')), (45, 25))

