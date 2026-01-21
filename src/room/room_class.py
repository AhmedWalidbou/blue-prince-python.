from typing import Dict, List, Any, Optional
from src.inventory.inventory_class import Inventory
# --- NEW IMPORT ---
from src.effects.effect_base import AbstractEffect

class Room:
    """
    Represents a single room in the manor.
    This is a pure data class, decoupled from Pygame.
    """
    def __init__(self, name: str, image_path: str, description: str = "",
                 doors: Optional[Dict[str, Dict[str, Any]]] = None,
                 items: Optional[List[Dict[str, Any]]] = None,
                 gem_cost: int = 0, rarity: int = 0, color: str = "blue",
                 # --- MODIFIED: Type hint changed from Dict to AbstractEffect ---
                 effect: Optional[AbstractEffect] = None,
                 placement_conditions: Optional[List[str]] = None):
        self.name: str = name
        self.image_path: str = image_path
        self.description: str = description
        self.color: str = color
        # --- MODIFIED: self.effect is now an object or None ---
        self.effect: Optional[AbstractEffect] = effect

        self.doors: Dict[str, Dict[str, Any]] = doors or {}

        self.items = items or []
        self.gem_cost = gem_cost
        self.rarity = rarity
        self.placement_conditions = placement_conditions or []

        self.is_chosen = False
        self.player_present = False
        self.is_discovered = False
        self.grid_position: Optional[tuple] = None

        self.chests: List[Dict[str, Any]] = []
        self.lockers: List[Dict[str, Any]] = []
        self.digging_spots: List[Dict[str, Any]] = []
        
        self.rank_events: Dict[int, Dict[str, Any]] = {}
        if name.lower() == "dining room":
            self.rank_events[8] = {
                "type": "dinner_served",
                "description": "Dinner is served",
                "action": "Take meal",
                "effect": {"type": "gain_steps", "amount": 25}
            }

    def has_door(self, direction: str) -> bool:
        return self.doors.get(direction, {}).get('exists', False)

    def get_door_level(self, direction: str) -> int:
        return self.doors.get(direction, {}).get('level', 0)

    def set_door_level(self, direction: str, level: int):
        if direction in self.doors:
            self.doors[direction]['level'] = level

    def get_details(self) -> str:
        """Returns a string with the room's details."""
        details = f"Room: {self.name}\n{self.description}\nColor: {self.color}\n"
        if self.items:
            item_names = [item.get('name', 'Unknown') for item in self.items]
            details += "Items: " + ", ".join(item_names) + "\n"
        else:
            details += "No items in this room.\n"
        if self.effect:
            # --- MODIFIED: Get type from effect object ---
            details += f"Effect: {self.effect.type}\n"

        if self.chests:
            closed_chests = sum(1 for chest in self.chests if not chest.get("opened", False))
            details += f"Chests: {closed_chests} unopened\n"
        if self.lockers:
            closed_lockers = sum(1 for locker in self.lockers if not locker.get("opened", False))
            details += f"Lockers: {closed_lockers} unopened\n"
        if self.digging_spots:
            undug_spots = sum(1 for spot in self.digging_spots if not spot.get("dug", False))
            details += f"Digging spots: {undug_spots} undug\n"

        return details

    def add_chest(self, loot: Optional[List[Dict[str, Any]]] = None):
        """Add a chest to the room with optional pre-defined loot."""
        self.chests.append({"opened": False, "loot": loot or []})

    def add_locker(self, loot: Optional[List[Dict[str, Any]]] = None):
        """Add a locker to the room with optional pre-defined loot."""
        self.lockers.append({"opened": False, "loot": loot or []})

    def add_digging_spot(self, loot: Optional[List[Dict[str, Any]]] = None):
        """Add a digging spot to the room with optional pre-defined loot."""
        self.digging_spots.append({"dug": False, "loot": loot or []})

    def open_chest(self, index: int) -> List[Dict[str, Any]]:
        """Open a chest and return its loot. Returns empty list if already opened or invalid index."""
        if 0 <= index < len(self.chests) and not self.chests[index]["opened"]:
            self.chests[index]["opened"] = True
            return self.chests[index]["loot"]
        return []

    def open_locker(self, index: int) -> List[Dict[str, Any]]:
        """Open a locker and return its loot. Returns empty list if already opened or invalid index."""
        if 0 <= index < len(self.lockers) and not self.lockers[index]["opened"]:
            self.lockers[index]["opened"] = True
            return self.lockers[index]["loot"]
        return []

    def dig_spot(self, index: int) -> List[Dict[str, Any]]:
        """Dig a spot and return its loot. Returns empty list if already dug or invalid index."""
        if 0 <= index < len(self.digging_spots) and not self.digging_spots[index]["dug"]:
            self.digging_spots[index]["dug"] = True
            return self.digging_spots[index]["loot"]
        return []

    def serialize(self) -> dict:
        """Serialize room state for saving."""
        # --- MODIFIED: Serialize effect back to dict ---
        effect_data = {
            "type": self.effect.type,
            "amount": self.effect.amount
        } if self.effect else None
        # --- END MODIFIED ---
        
        return {
            "name": self.name,
            "description": self.description,
            "color": self.color,
            # --- MODIFIED: Save the raw data dict ---
            "effect": effect_data,
            # --- END MODIFIED ---
            "doors": self.doors,
            "items": self.items,
            "gem_cost": self.gem_cost,
            "rarity": self.rarity,
            "placement_conditions": self.placement_conditions,
            "is_chosen": self.is_chosen,
            "player_present": self.player_present,
            "is_discovered": self.is_discovered,
            "grid_position": self.grid_position,
            "chests": self.chests,
            "lockers": self.lockers,
            "digging_spots": self.digging_spots,
            "image_path": self.image_path
        }