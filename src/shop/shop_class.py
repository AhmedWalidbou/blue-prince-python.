"""
Shop mechanics for yellow rooms.
"""

from typing import List, Dict, Any
from src.shop.shop_items import SHOP_ITEMS
from src.inventory.inventory_class import Inventory


class Shop:
    """Handles shop interactions in yellow rooms."""

    def __init__(self):
        self.items = SHOP_ITEMS.copy()
        self.selected_item_index = 0

    def is_shop_room(self, room) -> bool:
        """Check if a room is a shop (yellow color)."""
        return room.color == "yellow"

    def get_available_items(self) -> List[Dict[str, Any]]:
        """Get all available shop items."""
        return self.items

    def can_afford_item(self, inventory: Inventory, item_index: int) -> bool:
        """Check if player can afford the selected item."""
        if 0 <= item_index < len(self.items):
            item = self.items[item_index]
            return inventory.state["gold"] >= item["cost"]
        return False

    def purchase_item(self, inventory: Inventory, item_index: int) -> str:
        """
        Attempt to purchase an item.
        Returns success message or error message.
        """
        if not (0 <= item_index < len(self.items)):
            return "Invalid item selection"

        item = self.items[item_index]

        if inventory.state["gold"] < item["cost"]:
            return "Not enough gold"

        # Deduct gold
        inventory.state["gold"] -= item["cost"]

        # Add item to inventory
        item_type = item["type"]
        amount = item["amount"]

        if item_type == "gems":
            inventory.add_gems(amount)
        elif item_type == "keys":
            inventory.add_keys(amount)
        elif item_type == "dice":
            inventory.add_dice(amount)
        elif item_type == "food":
            inventory.add_food(item["name"].lower())
        elif item_type == "permanent":
            inventory.unlock(item["name"].lower().replace(" ", "_").replace("'", ""))

        return f"Successfully purchased {item['name']}"

    def select_next_item(self):
        """Select the next item in the shop."""
        self.selected_item_index = (self.selected_item_index + 1) % len(self.items)

    def select_previous_item(self):
        """Select the previous item in the shop."""
        self.selected_item_index = (self.selected_item_index - 1) % len(self.items)

    def get_selected_item(self) -> Dict[str, Any]:
        """Get the currently selected item."""
        if 0 <= self.selected_item_index < len(self.items):
            return self.items[self.selected_item_index]
        return {}

    def serialize(self) -> dict:
        """Serialize shop state for saving."""
        return {
            "items": self.items,
            "selected_item_index": self.selected_item_index
        }

    def deserialize(self, data: dict) -> None:
        """Deserialize shop state from saved data."""
        self.items = data.get("items", SHOP_ITEMS.copy())
        self.selected_item_index = data.get("selected_item_index", 0)