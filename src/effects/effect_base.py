from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Optional, Dict, Any

if TYPE_CHECKING:
    # Import full classes for type-checking to avoid circular imports
    from src.game_logic.game_class import Game
    from src.room.room_class import Room

class AbstractEffect(ABC):
    """
    Abstract Base Class for all room special effects.
    This satisfies the 'au moins une classe abstraite' requirement.
    """
    def __init__(self, effect_data: dict):
        self.type: str = effect_data.get("type", "unknown")
        self.amount: int = effect_data.get("amount", 0)

    @abstractmethod
    def apply(self, game: 'Game', room: 'Room'):
        """
        Apply the effect. This method is called when the effect is triggered.
        'on_enter' effects are applied when entering the room.
        'passive' effects might be checked by other systems.
        """
        pass

    def is_passive(self) -> bool:
        """
        Returns True if the effect is a passive modifier
        (e.g., 'increase_green_room_chance').
        """
        return False

    # --- NEW METHOD ---
    def serialize(self) -> Dict[str, Any]:
        """
        Returns a dictionary representation of the effect for saving.
        """
        return {
            "type": self.type,
            "amount": self.amount
        }
    # --- END NEW METHOD ---