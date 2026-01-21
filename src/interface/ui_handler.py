import pygame
import os
from typing import List, Dict, Any, Optional
from src.constants import *
from src.game_logic.game_class import Game
from src.utils.asset_loader import AssetLoader


class UIHandler:
    """Handles all UI screens and user interface elements."""

    def __init__(self, screen: pygame.Surface, game: Game, assets: AssetLoader):
        self.screen = screen
        self.game = game
        self.assets = assets
        self.tooltip_text = ""
        self.tooltip_timer = 0
        self.tooltip_position = (0, 0)
        self.status_message = ""
        self.status_timer = 0
        self.animation_timer = 0
        self.fade_alpha = 255

        # --- REMOVED ---
        # pygame.mixer.init() - Moved to Interface class
        # self.sounds = {} - Now handled by AssetLoader
        # self._load_sounds() - Now handled by AssetLoader
        # --- END REMOVED ---

    def _get_font(self, size_key: str) -> pygame.font.Font:
        """Helper to get font from asset loader."""
        return self.assets.get_font(size_key)

    def draw_room_selection_screen(self) -> None:
        """Draw the room selection screen."""
        self.screen.fill(BG_COLOR)

        title_text = self._get_font('l').render("Choose a Room", True, TEXT_ACCENT_COLOR)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH / 2, 50))
        self.screen.blit(title_text, title_rect)

        gem_info = self._get_font('s').render("Use arrow keys to select, Enter to confirm", True, TEXT_COLOR)
        gem_rect = gem_info.get_rect(center=(SCREEN_WIDTH / 2, 80))
        self.screen.blit(gem_info, gem_rect)

        if self.game.player.inventory.has_dice():
            dice_count = self.game.player.inventory.state['dice']
            reroll_text = self._get_font('s').render(f"Press D to re-roll (Dice: {dice_count})", True, TEXT_ACCENT_COLOR)
            reroll_rect = reroll_text.get_rect(center=(SCREEN_WIDTH / 2, 110))
            self.screen.blit(reroll_text, reroll_rect)

        for i, room_data in enumerate(self.game.room_choices):
            x = SCREEN_WIDTH / 2 - (len(self.game.room_choices) * ROOM_SELECTION_SPACING) / 2 + i * ROOM_SELECTION_SPACING
            y = SCREEN_HEIGHT / 2 - 100

            # --- MODIFIED: Get image from AssetLoader ---
            # Removed try...except block, as AssetLoader handles errors.
            # Removed all manual path joining.
            room_image = self.assets.get_image(room_data['image_path'], ROOM_IMAGE_SIZE)

            rect = room_image.get_rect(center=(x + ROOM_IMAGE_SIZE[0] // 2, y + ROOM_IMAGE_SIZE[1] // 2))
            self.screen.blit(room_image, rect.topleft)

            name_text = self._get_font('s').render(room_data['name'], True, TEXT_COLOR)
            cost_text = self._get_font('s').render(f"Gems: {room_data.get('gem_cost', 0)}", True, TEXT_COLOR)
            self.screen.blit(name_text, (x, y + ROOM_NAME_Y_OFFSET))
            self.screen.blit(cost_text, (x, y + ROOM_COST_Y_OFFSET))

            if i == self.game.selected_room_index:
                pygame.draw.rect(self.screen, TEXT_ACCENT_COLOR, rect, 3)
            # --- END MODIFIED ---
            
            
    def draw_food_selection_screen(self) -> None:
        """Draw the food selection screen."""
        self.screen.fill(BG_COLOR)

        title_text = self._get_font('l').render("Choose Food to Eat", True, TEXT_ACCENT_COLOR)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH / 2, 50))
        self.screen.blit(title_text, title_rect)

        controls_text = self._get_font('s').render("Use arrow keys to select, Enter to eat, Escape to cancel", True, TEXT_COLOR)
        controls_rect = controls_text.get_rect(center=(SCREEN_WIDTH / 2, 80))
        self.screen.blit(controls_text, controls_rect)

        food_items = self.game.player.inventory.state["food"]
        if not food_items:
            no_food_text = self._get_font('m').render("No food available", True, TEXT_COLOR)
            no_food_rect = no_food_text.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2))
            self.screen.blit(no_food_text, no_food_rect)
            return

        for i, food in enumerate(food_items):
            x = SCREEN_WIDTH / 2 - (len(food_items) * FOOD_SELECTION_SPACING) / 2 + i * FOOD_SELECTION_SPACING
            y = SCREEN_HEIGHT / 2 - 50

            pygame.draw.circle(self.screen, ITEM_FOOD_COLOR, (x + FOOD_SELECTION_SPACING // 2, y + FOOD_ICON_SIZE), FOOD_ICON_SIZE)

            food_text = self._get_font('s').render(food, True, TEXT_COLOR)
            self.screen.blit(food_text, (x + 50, y + FOOD_TEXT_Y_OFFSET))

            from constants import FOOD_VALUES
            steps_gained = FOOD_VALUES.get(food, 0)
            steps_text = self._get_font('s').render(f"+{steps_gained} steps", True, TEXT_COLOR)
            self.screen.blit(steps_text, (x + 35, y + FOOD_STEPS_Y_OFFSET))

            if i == self.game.selected_food_index:
                pygame.draw.rect(self.screen, TEXT_ACCENT_COLOR, (x + 25, y, FOOD_SELECTION_RECT_SIZE[0], FOOD_SELECTION_RECT_SIZE[1]), 3)

    def draw_shop_screen(self) -> None:
        """Draw the shop screen."""
        self.screen.fill(BG_COLOR)

        title_text = self._get_font('l').render("Shop - Spend Your Gold!", True, TEXT_ACCENT_COLOR)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH / 2, 50))
        self.screen.blit(title_text, title_rect)

        gold_text = self._get_font('m').render(f"Gold: {self.game.player.inventory.state['gold']}", True, ITEM_GOLD_COLOR)
        gold_rect = gold_text.get_rect(center=(SCREEN_WIDTH / 2, 100))
        self.screen.blit(gold_text, gold_rect)

        shop_items = self.game.shop.get_available_items()
        if not shop_items:
            no_items_text = self._get_font('m').render("No items available", True, TEXT_COLOR)
            no_items_rect = no_items_text.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2))
            self.screen.blit(no_items_text, no_items_rect)
            return

        start_x = (SCREEN_WIDTH - (SHOP_ITEMS_PER_ROW * SHOP_ITEM_WIDTH)) // 2
        start_y = SHOP_ITEM_START_Y

        for i, item in enumerate(shop_items):
            row = i // SHOP_ITEMS_PER_ROW
            col = i % SHOP_ITEMS_PER_ROW
            x = start_x + col * SHOP_ITEM_WIDTH
            y = start_y + row * SHOP_ITEM_HEIGHT

            item_rect = pygame.Rect(x + SHOP_ITEM_PADDING, y + SHOP_ITEM_PADDING,
                                  SHOP_ITEM_WIDTH - 2 * SHOP_ITEM_PADDING, SHOP_ITEM_HEIGHT - 2 * SHOP_ITEM_PADDING)
            pygame.draw.rect(self.screen, UI_BG_COLOR, item_rect)
            pygame.draw.rect(self.screen, TEXT_COLOR, item_rect, 2)

            name_text = self._get_font('s').render(item["name"], True, TEXT_COLOR)
            self.screen.blit(name_text, (x + 20, y + 20))

            cost_text = self._get_font('s').render(f"Cost: {item['cost']} gold", True, ITEM_GOLD_COLOR)
            self.screen.blit(cost_text, (x + 20, y + 45))

            desc_text = self._get_font('s').render(item["description"], True, TEXT_COLOR)
            self.screen.blit(desc_text, (x + 20, y + 70))

            if i == self.game.shop.selected_item_index:
                pygame.draw.rect(self.screen, TEXT_ACCENT_COLOR, item_rect, 3)

        instructions_text = self._get_font('s').render("Use arrow keys to select, Enter to buy, Escape to exit", True, TEXT_COLOR)
        instructions_rect = instructions_text.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT - 30))
        self.screen.blit(instructions_text, instructions_rect)

    def draw_welcome_screen(self) -> None:
        """Draw the welcome screen."""
        bg_color = BLACK if HIGH_CONTRAST_MODE else BG_COLOR
        self.screen.fill(bg_color)

        title_color = WHITE if HIGH_CONTRAST_MODE else TEXT_ACCENT_COLOR
        title_font = self._get_font('xl')
        title_text = title_font.render("Blue Prince", True, title_color)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 50))
        self.screen.blit(title_text, title_rect)

        subtitle_color = WHITE if HIGH_CONTRAST_MODE else TEXT_COLOR
        subtitle_font = self._get_font('l' if LARGE_TEXT_MODE else 'm')
        subtitle_text = subtitle_font.render("Press any key to start", True, subtitle_color)
        subtitle_rect = subtitle_text.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 50))
        self.screen.blit(subtitle_text, subtitle_rect)

        if hasattr(self.game, 'stats') and self.game.stats["games_won"] > 0:
            stats_color = WHITE if HIGH_CONTRAST_MODE else TEXT_COLOR
            stats_font = self._get_font('m' if LARGE_TEXT_MODE else 's')
            stats_text = stats_font.render(f"Games Won: {self.game.stats['games_won']} | Best: {max(self.game.stats.get('rooms_explored', 0), 0)} rooms", True, stats_color)
            stats_rect = stats_text.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT - 50))
            self.screen.blit(stats_text, stats_rect)

    def draw_game_over_screen(self) -> None:
        """Draw the game over screen."""
        self.screen.fill(BG_COLOR)
        title_text = self._get_font('xl').render("GAME OVER", True, PLAYER_COLOR)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 - 50))
        self.screen.blit(title_text, title_rect)

        subtitle_text = self._get_font('m').render("Press any key to exit", True, TEXT_COLOR)
        subtitle_rect = subtitle_text.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2 + 50))
        self.screen.blit(subtitle_text, subtitle_rect)

    def show_tooltip(self, text: str, position: tuple[int, int], duration: int = 120) -> None:
        """Show a tooltip at the specified position for a certain duration."""
        self.tooltip_text = text
        self.tooltip_position = position
        self.tooltip_timer = duration

    def draw_tooltip(self) -> None:
        """Draw the current tooltip if active."""
        if self.tooltip_timer > 0:
            text_surface = self._get_font('s').render(self.tooltip_text, True, TEXT_COLOR)
            padding = 8
            tooltip_rect = pygame.Rect(
                self.tooltip_position[0],
                self.tooltip_position[1],
                text_surface.get_width() + 2 * padding,
                text_surface.get_height() + 2 * padding
            )

            if tooltip_rect.right > SCREEN_WIDTH:
                tooltip_rect.right = SCREEN_WIDTH
            if tooltip_rect.bottom > SCREEN_HEIGHT:
                tooltip_rect.bottom = SCREEN_HEIGHT

            pygame.draw.rect(self.screen, UI_BG_COLOR, tooltip_rect)
            pygame.draw.rect(self.screen, TEXT_ACCENT_COLOR, tooltip_rect, 2)

            text_rect = text_surface.get_rect(center=tooltip_rect.center)
            self.screen.blit(text_surface, text_rect)

            self.tooltip_timer -= 1

    def show_status_message(self, message: str, duration: int = STATUS_MESSAGE_DURATION) -> None:
        """Show a status message at the top of the screen."""
        self.status_message = message
        self.status_timer = duration

    def draw_status_message(self) -> None:
        """Draw the current status message if active."""
        if self.status_timer > 0:
            font = self._get_font('l' if LARGE_TEXT_MODE else 'm')
            message_surface = font.render(self.status_message, True, TEXT_COLOR if not HIGH_CONTRAST_MODE else WHITE)
            padding = 10
            bg_surface = pygame.Surface((message_surface.get_width() + 2 * padding,
                                       message_surface.get_height() + 2 * padding))
            bg_surface.set_alpha(200)
            bg_color = BLACK if HIGH_CONTRAST_MODE else UI_BG_COLOR
            bg_surface.fill(bg_color)

            bg_rect = bg_surface.get_rect(center=(SCREEN_WIDTH / 2, 40))
            self.screen.blit(bg_surface, bg_rect)

            text_rect = message_surface.get_rect(center=(SCREEN_WIDTH / 2, 40))
            self.screen.blit(message_surface, text_rect)

            self.status_timer -= 1

    # --- REMOVED ---
    # _load_sounds() method is gone
    # --- END REMOVED ---

    def play_sound(self, sound_name: str) -> None:
        """Play a sound effect."""
        # --- MODIFIED ---
        # Get sound from asset loader instead of self.sounds
        sound = self.assets.get_sound(sound_name)
        if sound:
            sound.play()
        # --- END MODIFIED ---

    def draw_help_text(self) -> None:
        """Draw help text in the bottom right corner."""
        help_lines = [
            "Controls:",
            "ZQSD/Arrows - Move",
            "Space/Enter - Confirm/Interact",
            "E - Eat food",
            "C - Open chest",
            "L - Open locker",
            "Shift+D - Dig spot",
            "F5 - Save game",
            "F9 - Load game",
            "Escape - Exit menus"
        ]

        start_x = SCREEN_WIDTH - 200
        start_y = SCREEN_HEIGHT - len(help_lines) * 25 - 20

        for i, line in enumerate(help_lines):
            color = TEXT_COLOR if i > 0 else TEXT_ACCENT_COLOR
            font = self._get_font('m' if LARGE_TEXT_MODE else 's')
            text_surface = font.render(line, True, color)
            self.screen.blit(text_surface, (start_x, start_y + i * (25 if not LARGE_TEXT_MODE else 30)))

    def draw_win_screen(self) -> None:
        """Draw the win screen."""
        self.screen.fill(BG_COLOR)
        title_text = self._get_font('xl').render("YOU WIN!", True, ITEM_GEM_COLOR)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH / 2, 80))
        self.screen.blit(title_text, title_rect)

        column_padding = 50
        stats_x = SCREEN_WIDTH / 2 - column_padding
        achievements_x = SCREEN_WIDTH / 2 + column_padding

        # --- Stats Column ---
        if hasattr(self.game, 'stats'):
            stats_title = self._get_font('l').render("Final Stats", True, TEXT_ACCENT_COLOR)
            stats_title_rect = stats_title.get_rect(topright=(stats_x, 160))
            self.screen.blit(stats_title, stats_title_rect)

            stats_lines = [
                f"Steps Taken: {self.game.stats['steps_taken']}",
                f"Rooms Explored: {self.game.stats['rooms_explored']}",
                f"Gold Collected: {self.game.stats['gold_collected']}",
                f"Gems Collected: {self.game.stats['gems_collected']}",
                f"Chests Opened: {self.game.stats['chests_opened']}",
                f"Lockers Opened: {self.game.stats['lockers_opened']}",
                f"Digging Spots Dug: {self.game.stats['digging_spots_dug']}",
                f"Food Eaten: {self.game.stats['food_eaten']}"
            ]
            for i, stat in enumerate(stats_lines):
                stat_text = self._get_font('m').render(stat, True, TEXT_COLOR)
                stat_rect = stat_text.get_rect(topright=(stats_x, 220 + i * 30))
                self.screen.blit(stat_text, stat_rect)

        # --- Achievements Column ---
        if hasattr(self.game, 'achievements'):
            ach_title = self._get_font('l').render("Achievements", True, TEXT_ACCENT_COLOR)
            ach_title_rect = ach_title.get_rect(topleft=(achievements_x, 160))
            self.screen.blit(ach_title, ach_title_rect)

            achievement_lines = []
            if self.game.achievements['victorious']:
                achievement_lines.append("✓ Victorious - Won the game!")
            if self.game.achievements['first_steps']:
                achievement_lines.append("✓ First Steps - Took 10 steps")
            if self.game.achievements['explorer']:
                achievement_lines.append("✓ Explorer - Explored 5 rooms")
            if self.game.achievements['treasure_hunter']:
                achievement_lines.append("✓ Treasure Hunter - Collected 100 gold")
            if self.game.achievements['lucky_find']:
                achievement_lines.append("✓ Lucky Find - Found 3 permanent items")
            if self.game.achievements['survivor']:
                achievement_lines.append("✓ Survivor - Survived with low steps")

            for i, achievement in enumerate(achievement_lines):
                ach_text = self._get_font('m').render(achievement, True, ITEM_GOLD_COLOR)
                ach_rect = ach_text.get_rect(topleft=(achievements_x, 220 + i * 30))
                self.screen.blit(ach_text, ach_rect)

        subtitle_text = self._get_font('m').render("Press any key to exit", True, TEXT_COLOR)
        subtitle_rect = subtitle_text.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT - 50))
        self.screen.blit(subtitle_text, subtitle_rect)