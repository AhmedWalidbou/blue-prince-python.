from abc import ABC, abstractmethod
from typing import Dict, Any, TYPE_CHECKING

if TYPE_CHECKING:
    # --- MODIFIED: Absolute import ---
    from src.inventory.inventory_class import Inventory
    # --- END MODIFIED ---

class Item(ABC):
    """Base class for all game items."""

    def __init__(self, item_data: Dict[str, Any]):
        self.type: str = item_data.get('type', '')
        self.name: str = item_data.get('name', '')
        self.amount: int = item_data.get('amount', 1)
        self.data: Dict[str, Any] = item_data

    @abstractmethod
    def apply_effect(self, inventory: 'Inventory') -> None:
        """Apply the item's effect to the inventory."""
        pass

    @abstractmethod
    def get_display_name(self) -> str:
        """Return the display name for the item."""
        pass

    def __str__(self) -> str:
        return f"{self.get_display_name()} (x{self.amount})"

class GoldItem(Item):
    """Gold currency item."""

    def apply_effect(self, inventory: 'Inventory') -> None:
        inventory.add_gold(self.amount)

    def get_display_name(self) -> str:
        return f"Gold ({self.amount})"

class GemItem(Item):
    """Gem currency item."""

    def apply_effect(self, inventory: 'Inventory') -> None:
        inventory.add_gems(self.amount)

    def get_display_name(self) -> str:
        return f"Gems ({self.amount})"

class KeyItem(Item):
    """Key item for unlocking doors."""

    def apply_effect(self, inventory: 'Inventory') -> None:
        inventory.add_keys(self.amount)

    def get_display_name(self) -> str:
        return f"Keys ({self.amount})"

class DiceItem(Item):
    """Dice item for random events."""

    def apply_effect(self, inventory: 'Inventory') -> None:
        inventory.add_dice(self.amount)

    def get_display_name(self) -> str:
        return f"Dice ({self.amount})"

class FoodItem(Item):
    """Food item that restores steps."""

    def apply_effect(self, inventory: 'Inventory') -> None:
        inventory.add_food(self.name)

    def get_display_name(self) -> str:
        return self.name

class PermanentItem(Item):
    """Permanent item that unlocks abilities."""

    def apply_effect(self, inventory: 'Inventory') -> None:
        inventory.unlock(self.name)

    def get_display_name(self) -> str:
        return self.name

def create_item(item_data: Dict[str, Any]) -> Item:
    """Factory function to create item instances."""
    item_type = item_data.get('type', '')

    item_classes = {
        'gold': GoldItem,
        'gems': GemItem,
        'keys': KeyItem,
        'dice': DiceItem,
        'food': FoodItem,
        'permanent': PermanentItem,
    }

    item_class = item_classes.get(item_type)
    if item_class:
        return item_class(item_data)
    else:
        raise ValueError(f"Unknown item type: {item_type}")