import random
from typing import Dict, List, Any, Optional
# --- MODIFIED: Absolute import ---
from src.project_types import Permanents
# --- END MODIFIED ---

class LootGenerator:
    """Handles random loot generation for chests, lockers, and digging spots."""

    # Base loot tables
    BASE_CHEST_LOOT_TABLE = [
        {"type": "gold", "amount": 10, "weight": 30},
        {"type": "gold", "amount": 20, "weight": 20},
        {"type": "gold", "amount": 30, "weight": 10},
        {"type": "gems", "amount": 1, "weight": 15},
        {"type": "gems", "amount": 2, "weight": 8},
        {"type": "keys", "amount": 1, "weight": 10},
        {"type": "keys", "amount": 2, "weight": 5},
        {"type": "dice", "amount": 1, "weight": 5},
        {"type": "food", "name": "apple", "weight": 12},
        {"type": "food", "name": "banana", "weight": 8},
        {"type": "food", "name": "cake", "weight": 3},
        {"type": "permanent", "name": "lockpick", "weight": 2},
        {"type": "permanent", "name": "shovel", "weight": 2},
    ]

    BASE_LOCKER_LOOT_TABLE = [
        {"type": "gold", "amount": 5, "weight": 25},
        {"type": "gold", "amount": 10, "weight": 20},
        {"type": "keys", "amount": 1, "weight": 20},
        {"type": "dice", "amount": 1, "weight": 15},
        {"type": "food", "name": "apple", "weight": 15},
        {"type": "food", "name": "sandwich", "weight": 5},
        {"type": "permanent", "name": "hammer", "weight": 3},
    ]

    BASE_DIGGING_LOOT_TABLE = [
        {"type": "gold", "amount": 5, "weight": 25},
        {"type": "gold", "amount": 15, "weight": 15},
        {"type": "gems", "amount": 1, "weight": 20},
        {"type": "keys", "amount": 1, "weight": 15},
        {"type": "dice", "amount": 1, "weight": 10},
        {"type": "food", "name": "apple", "weight": 10},
        {"type": "food", "name": "banana", "weight": 8},
        {"type": "permanent", "name": "lockpick", "weight": 3},
        {"type": "permanent", "name": "hammer", "weight": 2},
        {"type": "nothing", "weight": 10},  # Sometimes find nothing
    ]

    @staticmethod
    def _apply_loot_modifiers(
        base_table: List[Dict[str, Any]],
        permanents: Optional[Permanents] = None
    ) -> List[Dict[str, Any]]:
        """
        Applies permanent item effects to a loot table by modifying weights.
        """
        if permanents is None:
            return base_table

        modified_table = []
        
        # Check for item effects
        has_detector = permanents.get("metal_detector", False)
        has_rabbit_foot = permanents.get("lucky_rabbits_foot", False)

        for item in base_table:
            new_item = item.copy()
            item_type = new_item.get("type")
            
            # Rabbit's Foot: Increases chance of finding everything
            if has_rabbit_foot:
                # Let's say it doubles the "weight" (probability)
                new_item["weight"] *= 2

            # Metal Detector: Increases chance of finding gold and keys
            if has_detector and (item_type == "gold" or item_type == "keys"):
                # Double the weight again (if rabbit foot was also present)
                new_item["weight"] *= 2
            
            modified_table.append(new_item)
            
        return modified_table


    @staticmethod
    def generate_chest_loot(permanents: Optional[Permanents] = None) -> List[Dict[str, Any]]:
        """Generate random loot for a chest (1-3 items)."""
        num_items = random.choices([1, 2, 3], weights=[50, 30, 20])[0]
        loot = []
        
        # Apply modifiers to the table before choosing
        loot_table = LootGenerator._apply_loot_modifiers(
            LootGenerator.BASE_CHEST_LOOT_TABLE, permanents
        )

        for _ in range(num_items):
            item = LootGenerator._weighted_choice(loot_table)
            loot.append(item)

        return loot

    @staticmethod
    def generate_locker_loot(permanents: Optional[Permanents] = None) -> List[Dict[str, Any]]:
        """Generate random loot for a locker (1-2 items)."""
        num_items = random.choices([1, 2], weights=[70, 30])[0]
        loot = []

        loot_table = LootGenerator._apply_loot_modifiers(
            LootGenerator.BASE_LOCKER_LOOT_TABLE, permanents
        )

        for _ in range(num_items):
            item = LootGenerator._weighted_choice(loot_table)
            loot.append(item)

        return loot

    @staticmethod
    def generate_digging_loot(permanents: Optional[Permanents] = None) -> List[Dict[str, Any]]:
        """Generate random loot for digging (0-2 items)."""
        num_items = random.choices([0, 1, 2], weights=[20, 50, 30])[0]
        loot = []

        loot_table = LootGenerator._apply_loot_modifiers(
            LootGenerator.BASE_DIGGING_LOOT_TABLE, permanents
        )

        for _ in range(num_items):
            item = LootGenerator._weighted_choice(loot_table)
            if item.get("type") != "nothing":
                loot.append(item)

        return loot

    @staticmethod
    def _weighted_choice(table: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Select a random item from a weighted table."""
        total_weight = sum(item["weight"] for item in table)
        if total_weight == 0:
            # Fallback in case table is empty or all weights are zero
            return {"type": "nothing"}
            
        rand = random.uniform(0, total_weight)

        current_weight = 0
        for item in table:
            current_weight += item["weight"]
            if rand <= current_weight:
                # Return a copy without the weight
                return {k: v for k, v in item.items() if k != "weight"}
        
        # Should not be reachable, but as a fallback
        return {k: v for k, v in table[-1].items() if k != "weight"}