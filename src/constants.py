import pygame
import os

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
LIGHT_BLUE = (173, 216, 230)
DARK_BLUE = (0, 0, 139)
GRID_LINE_COLOR = (23, 63, 115)

# --- Professional Color Palette ---
# Backgrounds
BG_COLOR = (15, 23, 42) # Slate 900
UI_BG_COLOR = (30, 41, 59) # Slate 800

# Text
TEXT_COLOR = (226, 232, 240) # Slate 200
TEXT_ACCENT_COLOR = (253, 224, 71) # Yellow 300

# Player and Items
PLAYER_COLOR = WHITE
ITEM_GOLD_COLOR = (250, 204, 21) # Amber 400
ITEM_GEM_COLOR = (52, 211, 153) # Emerald 400
ITEM_KEY_COLOR = (249, 115, 22) # Orange 500
ITEM_DICE_COLOR = (167, 139, 250) # Violet 400
ITEM_FOOD_COLOR = (132, 204, 22) # Lime 500
ITEM_PERMANENT_COLOR = (236, 72, 153) # Pink 500

# Doors
DOOR_UNLOCKED_COLOR = (16, 185, 129) # Emerald 500
DOOR_LOCKED_COLOR = (234, 179, 8) # Amber 500
DOOR_DOUBLE_LOCKED_COLOR = (220, 38, 38) # Red 600

# Screen dimensions
CELL_SIZE = 70
GRID_COLS = 5
GRID_ROWS = 9
GRID_WIDTH = GRID_COLS * CELL_SIZE
SCREEN_WIDTH = CELL_SIZE * 12
SCREEN_HEIGHT = GRID_ROWS * CELL_SIZE

# UI Layout Constants
INVENTORY_START_X = GRID_WIDTH + 30
INVENTORY_START_Y = 50
LINE_HEIGHT = 30
FOOD_START_Y_OFFSET = 20
FOOD_ITEM_HEIGHT = 22

# Room Selection Constants
ROOM_SELECTION_SPACING = 200
ROOM_IMAGE_SIZE = (150, 150)
ROOM_NAME_Y_OFFSET = 160
ROOM_COST_Y_OFFSET = 190

# Food Selection Constants
FOOD_SELECTION_SPACING = 150
FOOD_ICON_SIZE = 20
FOOD_TEXT_Y_OFFSET = 60
FOOD_STEPS_Y_OFFSET = 85
FOOD_SELECTION_RECT_SIZE = (100, 100)

# Shop Constants
SHOP_ITEMS_PER_ROW = 4
SHOP_ITEM_WIDTH = 180
SHOP_ITEM_HEIGHT = 120
SHOP_ITEM_PADDING = 10
SHOP_ITEM_START_Y = 150

# Animation Constants
ANIMATION_DURATION = 30
FADE_DURATION = 20
STATUS_MESSAGE_DURATION = 180  # 3 seconds at 60 FPS

# Sound Constants
SOUND_MOVE = "move.wav"
SOUND_COLLECT = "collect.wav"
SOUND_DOOR_OPEN = "door_open.wav"
SOUND_GAME_OVER = "game_over.wav"
SOUND_WIN = "win.wav"
SOUND_ACHIEVEMENT = "achievement.wav"
SOUND_EAT = "eat.wav"
SOUND_SHOP = "shop.wav"

# Item Rendering Constants
ITEM_SIZE = 8
ITEM_PADDING = 5
DOOR_SIZE = 10
PLAYER_RECT_MARGIN = 10

# Star shape constants for permanent items
STAR_POINTS = 5
STAR_OUTER_RADIUS_RATIO = 1.0
STAR_INNER_RADIUS_RATIO = 0.5

# Font settings
pygame.font.init() # Pygame.font.init is still needed
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FONT_PATH = os.path.join(BASE_DIR, "assets", "fonts", "JosefinSans-VariableFont_wght.ttf")
FONT_SIZE_S = 18
FONT_SIZE_M = 26
FONT_SIZE_L = 48
FONT_SIZE_XL = 72

# --- REMOVED FONT LOADING ---
# FONT_S, FONT_M, FONT_L, FONT_XL are no longer created here.
# They will be loaded by the AssetLoader.
# --- END REMOVAL ---

# Window Title
WINDOW_TITLE = "Blue Prince - The Game"

# Accessibility Constants
HIGH_CONTRAST_MODE = False  # Can be toggled for better visibility
LARGE_TEXT_MODE = False     # Can be toggled for larger fonts
SCREEN_READER_MODE = False  # For future screen reader support

# Inventory initial values
INITIAL_STEPS = 70
INITIAL_GOLD = 0
INITIAL_GEMS = 2
INITIAL_KEYS = 100
INITIAL_DICE = 0
INITIAL_PERMANENTS = {"lockpick": False, "hammer": False, "shovel": False, "metal_detector": False, "lucky_rabbits_foot": False}

# Food values
FOOD_VALUES = {"apple": 2, "banana": 3, "cake": 10, "sandwich": 15, "meal": 25}

# Door unlock costs
DOOR_LEVEL_UNLOCK_COST = {1: "key_or_lockpick", 2: "key_only"}