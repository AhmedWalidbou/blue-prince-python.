"""Validation utilities for game data integrity."""

from typing import Dict, Any, List, Optional
import os

class ValidationError(Exception):
    """Raised when validation fails."""
    pass

class GameValidators:
    """Collection of validation methods for game data."""

    @staticmethod
    def validate_room_data(room_data: Dict[str, Any]) -> None:
        """Validate room data structure."""
        required_fields = ['name', 'image_path', 'doors']
        for field in required_fields:
            if field not in room_data:
                raise ValidationError(f"Room data missing required field: {field}")

        # Validate doors structure
        if not isinstance(room_data['doors'], dict):
            raise ValidationError("Room doors must be a dictionary")

        valid_directions = {'north', 'south', 'east', 'west'}
        for direction, door_info in room_data['doors'].items():
            if direction not in valid_directions:
                raise ValidationError(f"Invalid door direction: {direction}")
            if not isinstance(door_info, dict) or 'exists' not in door_info:
                raise ValidationError(f"Invalid door info for direction {direction}")

        # Validate optional fields
        if 'rarity' in room_data and not isinstance(room_data['rarity'], int):
            raise ValidationError("Room rarity must be an integer")
        if 'gem_cost' in room_data and not isinstance(room_data['gem_cost'], int):
            raise ValidationError("Room gem_cost must be an integer")

    @staticmethod
    def validate_item_data(item_data: Dict[str, Any]) -> None:
        """Validate item data structure."""
        if 'type' not in item_data:
            raise ValidationError("Item data missing required field: type")

        valid_types = {'gold', 'gems', 'keys', 'dice', 'food', 'permanent'}
        if item_data['type'] not in valid_types:
            raise ValidationError(f"Invalid item type: {item_data['type']}")

        if 'amount' in item_data and not isinstance(item_data['amount'], int):
            raise ValidationError("Item amount must be an integer")

        if item_data['type'] == 'food' and 'name' not in item_data:
            raise ValidationError("Food items must have a name")

    @staticmethod
    def validate_effect_data(effect_data: Dict[str, Any]) -> None:
        """Validate effect data structure."""
        if 'type' not in effect_data:
            raise ValidationError("Effect data missing required field: type")

        valid_types = {
            'gain_steps', 'lose_steps', 'gain_gold', 'gain_gems',
            'disperse_gems', 'add_room_to_catalog',
            'increase_green_room_chance', 'increase_red_room_chance'
        }
        if effect_data['type'] not in valid_types:
            raise ValidationError(f"Invalid effect type: {effect_data['type']}")

        if 'amount' in effect_data and not isinstance(effect_data['amount'], int):
            raise ValidationError("Effect amount must be an integer")

    @staticmethod
    def validate_player_position(row: int, col: int, max_rows: int, max_cols: int) -> None:
        """Validate player position is within bounds."""
        if not (0 <= row < max_rows):
            raise ValidationError(f"Player row {row} is out of bounds (0-{max_rows-1})")
        if not (0 <= col < max_cols):
            raise ValidationError(f"Player col {col} is out of bounds (0-{max_cols-1})")

    @staticmethod
    def validate_inventory_state(inventory_state: Dict[str, Any]) -> None:
        """Validate inventory state structure."""
        required_fields = ['steps', 'gold', 'gems', 'keys', 'dice', 'food']
        for field in required_fields:
            if field not in inventory_state:
                raise ValidationError(f"Inventory missing required field: {field}")

        # Validate types
        int_fields = ['steps', 'gold', 'gems', 'keys', 'dice']
        for field in int_fields:
            if not isinstance(inventory_state[field], int) or inventory_state[field] < 0:
                raise ValidationError(f"Inventory field {field} must be a non-negative integer")

        if not isinstance(inventory_state['food'], list):
            raise ValidationError("Inventory food must be a list")

    @staticmethod
    def validate_file_exists(file_path: str) -> None:
        """Validate that a file exists."""
        if not os.path.exists(file_path):
            raise ValidationError(f"File does not exist: {file_path}")

    @staticmethod
    def validate_image_file(file_path: str) -> None:
        """Validate that a file is a valid image."""
        GameValidators.validate_file_exists(file_path)

        valid_extensions = {'.png', '.jpg', '.jpeg', '.bmp'}
        _, ext = os.path.splitext(file_path.lower())
        if ext not in valid_extensions:
            raise ValidationError(f"Invalid image file extension: {ext}")

    @staticmethod
    def validate_json_file(file_path: str) -> None:
        """Validate that a file is valid JSON."""
        GameValidators.validate_file_exists(file_path)

        try:
            import json
            with open(file_path, 'r', encoding='utf-8') as f:
                json.load(f)
        except json.JSONDecodeError as e:
            raise ValidationError(f"Invalid JSON in file {file_path}: {e}")
        except Exception as e:
            raise ValidationError(f"Error reading JSON file {file_path}: {e}")

    @staticmethod
    def validate_room_catalog(catalog: List[Dict[str, Any]]) -> None:
        """Validate entire room catalog."""
        if not isinstance(catalog, list):
            raise ValidationError("Room catalog must be a list")

        for i, room_data in enumerate(catalog):
            try:
                GameValidators.validate_room_data(room_data)
            except ValidationError as e:
                raise ValidationError(f"Room {i} validation failed: {e}") from e

    @staticmethod
    def validate_game_state(game_state: str) -> None:
        """Validate game state value."""
        valid_states = {
            'welcome', 'playing', 'room_selection', 'food_selection',
            'shop', 'game_over', 'win'
        }
        if game_state not in valid_states:
            raise ValidationError(f"Invalid game state: {game_state}")

    @staticmethod
    def validate_door_level(level: int) -> None:
        """Validate door lock level."""
        if not isinstance(level, int) or level < 0 or level > 2:
            raise ValidationError(f"Door level must be 0, 1, or 2, got {level}")