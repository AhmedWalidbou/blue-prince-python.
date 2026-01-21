from typing import TYPE_CHECKING, Optional, Dict, Any
from src.effects.effect_base import AbstractEffect

if TYPE_CHECKING:
    from src.game_logic.game_class import Game
    from src.room.room_class import Room

# --- Concrete Effect Classes ---

class GainStepsEffect(AbstractEffect):
    """Effect that grants steps to the player."""
    def apply(self, game: 'Game', room: 'Room'):
        game.player.inventory.gain_steps(self.amount)
        game._add_ui_event(
            'show_message', 
            text=f"{room.name} grants you {self.amount} steps!"
        )

class LoseStepsEffect(AbstractEffect):
    """Effect that removes steps from the player."""
    def apply(self, game: 'Game', room: 'Room'):
        for _ in range(self.amount):
            game.player.inventory.lose_step()
        game._add_ui_event(
            'show_message', 
            text=f"{room.name} drains {self.amount} steps!"
        )

class GainGoldEffect(AbstractEffect):
    """Effect that grants gold to the player."""
    def apply(self, game: 'Game', room: 'Room'):
        game.player.inventory.add_gold(self.amount)
        game._add_ui_event(
            'show_message', 
            text=f"You find {self.amount} gold in the {room.name}!"
        )

class GainGemsEffect(AbstractEffect):
    """Effect that grants gems to the player."""
    def apply(self, game: 'Game', room: 'Room'):
        game.player.inventory.add_gems(self.amount)
        game._add_ui_event(
            'show_message', 
            text=f"You find {self.amount} gems in the {room.name}!"
        )

class DisperseGemsEffect(AbstractEffect):
    """Effect that scatters gems to other discovered rooms."""
    def apply(self, game: 'Game', room: 'Room'):
        game.manor.disperse_items("gems", self.amount)
        game._add_ui_event(
            'show_message', 
            text=f"{room.name} scatters {self.amount} gems to other rooms!"
        )

class AddRoomToCatalogEffect(AbstractEffect):
    """Effect that adds a copy of this room to the 'pioche'."""
    def apply(self, game: 'Game', room: 'Room'):
        game.manor.add_room_to_catalog(room)
        game._add_ui_event(
            'show_message', 
            text=f"The {room.name} reveals new possibilities..."
        )

# --- Passive Effects ---

class PassiveEffect(AbstractEffect):
    """Base for passive effects that don't have an 'apply' action."""
    def apply(self, game: 'Game', room: 'Room'):
        # Passive effects do nothing on 'apply'
        pass
    
    def is_passive(self) -> bool:
        return True

class IncreaseGreenRoomChanceEffect(PassiveEffect):
    """Passively increases the chance of drawing green rooms."""
    pass

class IncreaseRedRoomChanceEffect(PassiveEffect):
    """Passively increases the chance of drawing red rooms."""
    pass

class IncreaseObjectFindChanceEffect(PassiveEffect):
    """Passively increases the chance of finding objects."""
    pass

class RedrawWithGemsEffect(PassiveEffect):
    """Passively allows re-rolling with gems."""
    pass

# --- Factory ---

EFFECT_CLASS_MAP = {
    "gain_steps": GainStepsEffect,
    "lose_steps": LoseStepsEffect,
    "heal": GainStepsEffect,  # 'heal' is treated as 'gain_steps'
    "gain_gold": GainGoldEffect,
    "gain_gems": GainGemsEffect,
    "disperse_gems": DisperseGemsEffect,
    "add_room_to_catalog": AddRoomToCatalogEffect,
    "gain_steps_on_enter": GainStepsEffect,
    
    # Passive Effects
    "increase_green_room_chance": IncreaseGreenRoomChanceEffect,
    "increase_red_room_chance": IncreaseRedRoomChanceEffect,
    "increase_object_find_chance": IncreaseObjectFindChanceEffect,
    "redraw_with_gems": RedrawWithGemsEffect,
}

def create_effect(effect_data: Optional[Dict[str, Any]]) -> Optional[AbstractEffect]:
    """
    Factory function to create an effect instance from raw data.
    """
    if not effect_data:
        return None
    
    effect_type = effect_data.get("type")
    effect_class = EFFECT_CLASS_MAP.get(effect_type)
    
    if effect_class:
        return effect_class(effect_data)
    else:
        print(f"Warning: Unknown effect type '{effect_type}'. No effect created.")
        return None