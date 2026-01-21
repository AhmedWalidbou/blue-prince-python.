import pygame
import math
from typing import Dict, List, Any, Optional
from src.constants import *
from src.room.room_class import Room
from src.game_logic.game_class import Game
from src.utils.asset_loader import AssetLoader

class Renderer:
    """Handles all rendering operations for the game interface."""

    def __init__(self, screen: pygame.Surface, game: Game, assets: AssetLoader):
        self.screen = screen
        self.game = game
        self.assets = assets

    def draw_manor_and_grid(self) -> None:
        """Draw the manor grid and all rooms."""
        for row in range(GRID_ROWS):
            for col in range(GRID_COLS):
                rect = pygame.Rect(col * CELL_SIZE, row * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                room = self.game.manor.get_room(row, col)
                if room:
                    room_image = self.assets.get_image(room.image_path, (CELL_SIZE, CELL_SIZE))
                    self.screen.blit(room_image, rect.topleft)
                    self._draw_doors(room, rect)
                    self._draw_items(room, rect)
                pygame.draw.rect(self.screen, GRID_LINE_COLOR, rect, 1)
                
    def _draw_items(self, room: Room, rect: pygame.Rect) -> None:
        """Draw items in a room with anti-aliasing."""
        item_colors = {
            "gold": ITEM_GOLD_COLOR,
            "gem": ITEM_GEM_COLOR,
            "key": ITEM_KEY_COLOR,
            "dice": ITEM_DICE_COLOR,
            "food": ITEM_FOOD_COLOR,
            "permanent": ITEM_PERMANENT_COLOR
        }

        for i, item in enumerate(room.items):
            item_type = item.get('type')
            color = item_colors.get(item_type, (200, 200, 200))

            item_x = rect.left + ITEM_PADDING + i * (ITEM_SIZE + ITEM_PADDING)
            item_y = rect.top + ITEM_PADDING

            if item_type == 'gem':
                points = [
                    (item_x + ITEM_SIZE // 2, item_y),
                    (item_x + ITEM_SIZE, item_y + ITEM_SIZE // 2),
                    (item_x + ITEM_SIZE // 2, item_y + ITEM_SIZE),
                    (item_x, item_y + ITEM_SIZE // 2)
                ]
                pygame.draw.polygon(self.screen, color, points)
            elif item_type == 'permanent':
                # Simplified star drawing for clarity
                center_x, center_y = item_x + ITEM_SIZE // 2, item_y + ITEM_SIZE // 2
                radius = ITEM_SIZE // 2
                points = []
                for j in range(STAR_POINTS * 2):
                    r = radius if j % 2 == 0 else radius * STAR_INNER_RADIUS_RATIO
                    angle = j * math.pi / STAR_POINTS
                    points.append((center_x + r * math.sin(angle), center_y - r * math.cos(angle)))
                pygame.draw.polygon(self.screen, color, points)
            else:
                # Use anti-aliased circle drawing if available, otherwise fallback
                try:
                    pygame.draw.aacircle(self.screen, color, int(item_x + ITEM_SIZE / 2), int(item_y + ITEM_SIZE / 2), int(ITEM_SIZE / 2))
                except AttributeError:
                    pygame.draw.circle(self.screen, color, (item_x + ITEM_SIZE // 2, item_y + ITEM_SIZE // 2), ITEM_SIZE // 2)

    def _draw_doors(self, room: Room, rect: pygame.Rect) -> None:
        """Draw doors in a room with visual feedback for pending moves."""
        door_colors = {
            0: DOOR_UNLOCKED_COLOR,
            1: DOOR_LOCKED_COLOR,
            2: DOOR_DOUBLE_LOCKED_COLOR
        }

        for direction, door_info in room.doors.items():
            if door_info.get('exists'):
                level = door_info.get('level', 0)
                color = door_colors.get(level, (128, 128, 128))

                if (hasattr(self.game, 'pending_move') and self.game.pending_move and
                    room.grid_position == (self.game.player.row, self.game.player.col)):
                    d_row, d_col = self.game.pending_move
                    pending_direction = ""
                    if d_row == -1: pending_direction = "north"
                    elif d_row == 1: pending_direction = "south"
                    elif d_col == -1: pending_direction = "west"
                    elif d_col == 1: pending_direction = "east"

                    if direction == pending_direction:
                        color = (255, 255, 0)

                if direction == 'north':
                    door_rect = pygame.Rect(rect.left + rect.width // 2 - DOOR_SIZE // 2, rect.top, DOOR_SIZE, 5)
                elif direction == 'south':
                    door_rect = pygame.Rect(rect.left + rect.width // 2 - DOOR_SIZE // 2, rect.bottom - 5, DOOR_SIZE, 5)
                elif direction == 'west':
                    door_rect = pygame.Rect(rect.left, rect.top + rect.height // 2 - DOOR_SIZE // 2, 5, DOOR_SIZE)
                elif direction == 'east':
                    door_rect = pygame.Rect(rect.right - 5, rect.top + rect.height // 2 - DOOR_SIZE // 2, 5, DOOR_SIZE)

                pygame.draw.rect(self.screen, color, door_rect)

    def draw_player(self) -> None:
        """Draw the player's current room with a highlighted border."""
        player_x = self.game.player.col * CELL_SIZE
        player_y = self.game.player.row * CELL_SIZE
        player_rect = pygame.Rect(player_x, player_y, CELL_SIZE, CELL_SIZE)
        
        # Draw a subtle border around the current room
        pygame.draw.rect(self.screen, (200, 200, 200), player_rect, 1)

    def draw_inventory(self) -> None:
        """Draw the player's inventory panel with a clean layout."""
        start_x = INVENTORY_START_X
        current_y = INVENTORY_START_Y
        inv = self.game.player.inventory.state

        font_m = self.assets.get_font('m')
        font_s = self.assets.get_font('s')

        # --- Draw Counters ---
        counters_title = font_m.render("Status:", True, TEXT_ACCENT_COLOR)
        self.screen.blit(counters_title, (start_x, current_y))
        current_y += LINE_HEIGHT

        counter_labels = [
            f"Steps: {inv['steps']}",
            f"Coins: {inv['gold']}",
            f"Gems: {inv['gems']}",
            f"Keys: {inv['keys']}",
            f"Dice: {inv['dice']}",
        ]
        for text in counter_labels:
            text_surface = font_m.render(text, True, TEXT_COLOR)
            self.screen.blit(text_surface, (start_x, current_y))
            current_y += LINE_HEIGHT
        
        current_y += 20 # Spacer

        # --- Draw Permanent Items ---
        perm_title = font_m.render("Tools:", True, TEXT_ACCENT_COLOR)
        self.screen.blit(perm_title, (start_x, current_y))
        current_y += LINE_HEIGHT

        perm_items = [item for item, owned in inv["permanents"].items() if owned]
        if not perm_items:
            none_text = font_s.render("- None", True, TEXT_COLOR)
            self.screen.blit(none_text, (start_x + 20, current_y))
            current_y += FOOD_ITEM_HEIGHT
        else:
            for item_name in perm_items:
                item_text = font_s.render(f"- {item_name.replace('_', ' ').title()}", True, TEXT_COLOR)
                self.screen.blit(item_text, (start_x + 20, current_y))
                current_y += FOOD_ITEM_HEIGHT
        
        current_y += 20 # Spacer

        # --- Draw Food Items ---
        food_title = font_m.render("Food:", True, TEXT_ACCENT_COLOR)
        self.screen.blit(food_title, (start_x, current_y))
        current_y += LINE_HEIGHT

        if not inv['food']:
            none_text = font_s.render("- None", True, TEXT_COLOR)
            self.screen.blit(none_text, (start_x + 20, current_y))
        else:
            for food_item in inv['food']:
                food_text = font_s.render(f"- {food_item.title()}", True, TEXT_COLOR)
                # --- MODIFIED: Fixed copy-paste bug ---
                self.screen.blit(food_text, (start_x + 20, current_y))
                # --- END MODIFIED ---
                current_y += FOOD_ITEM_HEIGHT

    def draw_layout(self) -> None:
        """Draw the main game layout."""
        self.screen.fill(BG_COLOR)
        right_column_x = GRID_WIDTH
        right_column_width = SCREEN_WIDTH - GRID_WIDTH
        right_column_rect = pygame.Rect(right_column_x, 0, right_column_width, SCREEN_HEIGHT)
        pygame.draw.rect(self.screen, UI_BG_COLOR, right_column_rect)

        self.draw_manor_and_grid()
        self.draw_player()
        self.draw_inventory()