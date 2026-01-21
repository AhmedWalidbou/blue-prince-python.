import os
import pygame
import copy
from src.manor.manor_class import Manor
from src.player.player_class import Player
from src.room.room_class import Room
from src.loot.loot_generator import LootGenerator
from src.shop.shop_class import Shop
from typing import List, Dict, Any, Optional
from src.effects.room_effects import create_effect

class Game:
    def __init__(self, cell_size, grid_rows, grid_cols):
        self.manor = Manor(grid_rows, grid_cols, cell_size)
        self.player = Player(
            start_pos=(self.manor.GRID_ROWS - 1, self.manor.GRID_COLS // 2),
            cell_size=cell_size
        )
        self.game_state = "welcome"
        self.new_room_pos: Optional[tuple] = None
        # --- NEW: Store entry direction for new room ---
        self.new_room_entry_direction: Optional[str] = None
        # --- END NEW ---
        self.room_choices: List[Dict[str, Any]] = []
        self.selected_room_index: int = 0
        self.selected_food_index: int = 0
        self.active_effects: List[Any] = []
        self.shop = Shop()
        self.pending_move: Optional[tuple] = None
        self.ui_events: List[Dict[str, Any]] = []

        # Statistics tracking
        self.stats = {
            "steps_taken": 0,
            "rooms_explored": 0,
            "gold_collected": 0,
            "gems_collected": 0,
            "keys_collected": 0,
            "dice_collected": 0,
            "food_eaten": 0,
            "chests_opened": 0,
            "lockers_opened": 0,
            "digging_spots_dug": 0,
            "permanent_items_found": 0,
            "games_won": 0,
            "games_lost": 0
        }

        # Achievements
        self.achievements = {
            "first_steps": False,
            "explorer": False,
            "treasure_hunter": False,
            "lucky_find": False,
            "survivor": False,
            "victorious": False
        }

    def get_ui_events(self) -> List[Dict[str, Any]]:
        """Return and clear the current list of UI events."""
        events = self.ui_events
        self.ui_events = []
        return events
    
    def _add_ui_event(self, event_type: str, **kwargs):
        """Helper to add a new event to the UI queue."""
        event = {"type": event_type}
        event.update(kwargs)
        self.ui_events.append(event)

    def update(self) -> None:
        """Update game state each frame."""
        from validation.validators import GameValidators

        if self.game_state == "playing":
            GameValidators.validate_inventory_state(self.player.inventory.state)
            GameValidators.validate_game_state(self.game_state)

            if not self.player.inventory.is_alive():
                self.game_state = "game_over"
                self.stats["games_lost"] += 1
                self._add_ui_event('play_sound', name='game_over')
            elif self._check_no_progress():
                self.game_state = "game_over"
                self.stats["games_lost"] += 1
                self._add_ui_event('play_sound', name='game_over')

            current_room = self.manor.get_room(self.player.row, self.player.col)
            if current_room and current_room.name == "Antechamber":
                self.game_state = "win"
                self._add_ui_event('play_sound', name='win')

            self._check_achievements()
    
    def start_game(self):
        if self.game_state == "welcome":
            self.game_state = "playing"
            game_stats = ["steps_taken", "rooms_explored", "gold_collected", "gems_collected",
                         "keys_collected", "dice_collected", "food_eaten", "chests_opened",
                         "lockers_opened", "digging_spots_dug", "permanent_items_found"]
            for stat in game_stats:
                self.stats[stat] = 0

    def _apply_on_draw_effects(self):
        """
        Apply the 'on_draw' effects of the rooms in the room_choices.
        """
        for room_data in self.room_choices:
            if "on_draw_effect" in room_data:
                effect_data = room_data["on_draw_effect"]
                effect_type = effect_data.get("type")
                amount = effect_data.get("amount", 0)

                if effect_type == "gain_keys":
                    self.player.inventory.add_keys(amount)
                elif effect_type == "lose_steps":
                    for _ in range(amount):
                        self.player.inventory.lose_step()


    def _can_redraw(self):
        """Check if player can redraw room cards."""
        if self.player.inventory.has_dice():
            return True

        for effect in self.active_effects:
            if effect.type == "redraw_with_gems":
                return self.player.inventory.has_gems(1)
        return False

    def _collect_items_in_room(self, room):
        """
        Collect all items in the room and add them to the player's inventory.
        """
        print(f"DEBUG: Collecting items in {room.name}. Items: {room.items}")
        items_to_remove = []
        for item in room.items:
            item_type = item.get("type")
            amount = item.get("amount", 1)
            item_name = item.get("name")

            if item_type == "event_action":
                event_effect = item.get("event_effect", {})
                effect_type = event_effect.get("type")
                effect_amount = event_effect.get("amount", 0)
                if effect_type == "gain_steps":
                    self.player.inventory.gain_steps(effect_amount)
                    self._add_ui_event('show_message', text=f"You eat the meal and gain {effect_amount} steps.")
                items_to_remove.append(item)
                continue

            if item_type == "gold":
                self.player.inventory.add_gold(amount)
                self.stats["gold_collected"] += amount
            elif item_type == "gems":
                self.player.inventory.add_gems(amount)
                self.stats["gems_collected"] += amount
            elif item_type == "keys":
                self.player.inventory.add_keys(amount)
                self.stats["keys_collected"] += amount
            elif item_type == "dice":
                self.player.inventory.add_dice(amount)
                self.stats["dice_collected"] += amount
            elif item_type == "food":
                self.player.inventory.add_food(item_name)
            elif item_type == "permanent":
                self.player.inventory.unlock(item_name)
                self.stats["permanent_items_found"] += 1

            items_to_remove.append(item)

        for item in items_to_remove:
            room.items.remove(item)

    def open_chest(self, chest_index: int = 0):
        """Attempt to open a chest in the current room."""
        current_room = self.manor.get_room(self.player.row, self.player.col)
        
        if not current_room:
            message = "No room found"
            self._add_ui_event('show_message', text=message)
            return message
        if chest_index >= len(current_room.chests):
            message = "No chest found"
            self._add_ui_event('show_message', text=message)
            return message
        if current_room.chests[chest_index]["opened"]:
            message = "Chest already opened"
            self._add_ui_event('show_message', text=message)
            return message

        result = self.player.inventory.try_open_chest()
        if result != self.player.inventory.OK:
            self._add_ui_event('show_message', text=result)
            return result

        if not current_room.chests[chest_index]["loot"]:
            current_room.chests[chest_index]["loot"] = LootGenerator.generate_chest_loot(
                self.player.inventory.state["permanents"]
            )

        loot = current_room.open_chest(chest_index)
        self._collect_loot(loot)
        self.stats["chests_opened"] += 1

        message = "Chest opened successfully"
        self._add_ui_event('show_message', text=message)
        return message

    def open_locker(self, locker_index: int = 0):
        """Attempt to open a locker in the current room."""
        current_room = self.manor.get_room(self.player.row, self.player.col)
        
        if not current_room:
            message = "No room found"
            self._add_ui_event('show_message', text=message)
            return message
        if locker_index >= len(current_room.lockers):
            message = "No locker found"
            self._add_ui_event('show_message', text=message)
            return message
        if current_room.lockers[locker_index]["opened"]:
            message = "Locker already opened"
            self._add_ui_event('show_message', text=message)
            return message

        result = self.player.inventory.try_open_locker()
        if result != self.player.inventory.OK:
            self._add_ui_event('show_message', text=result)
            return result

        if not current_room.lockers[locker_index]["loot"]:
            current_room.lockers[locker_index]["loot"] = LootGenerator.generate_locker_loot(
                self.player.inventory.state["permanents"]
            )

        loot = current_room.open_locker(locker_index)
        self._collect_loot(loot)
        self.stats["lockers_opened"] += 1

        message = "Locker opened successfully"
        self._add_ui_event('show_message', text=message)
        return message

    def dig_spot(self, spot_index: int = 0):
        """Attempt to dig a spot in the current room."""
        current_room = self.manor.get_room(self.player.row, self.player.col)
        
        if not current_room:
            message = "No room found"
            self._add_ui_event('show_message', text=message)
            return message
        if spot_index >= len(current_room.digging_spots):
            message = "No digging spot found"
            self._add_ui_event('show_message', text=message)
            return message
        if current_room.digging_spots[spot_index]["dug"]:
            message = "Spot already dug"
            self._add_ui_event('show_message', text=message)
            return message

        result = self.player.inventory.try_dig()
        if result != self.player.inventory.OK:
            self._add_ui_event('show_message', text=result)
            return result

        if not current_room.digging_spots[spot_index]["loot"]:
            current_room.digging_spots[spot_index]["loot"] = LootGenerator.generate_digging_loot(
                self.player.inventory.state["permanents"]
            )

        loot = current_room.dig_spot(spot_index)
        self._collect_loot(loot)
        self.stats["digging_spots_dug"] += 1

        message = "Dug successfully"
        self._add_ui_event('show_message', text=message)
        return message

    def _collect_loot(self, loot: list):
        """Collect loot items and add them to player's inventory."""
        for item in loot:
            item_type = item.get("type")
            amount = item.get("amount", 1)
            item_name = item.get("name")

            if item_type == "gold":
                self.player.inventory.add_gold(amount)
                self.stats["gold_collected"] += amount
            elif item_type == "gems":
                self.player.inventory.add_gems(amount)
                self.stats["gems_collected"] += amount
            elif item_type == "keys":
                self.player.inventory.add_keys(amount)
                self.stats["keys_collected"] += amount
            elif item_type == "dice":
                self.player.inventory.add_dice(amount)
                self.stats["dice_collected"] += amount
            elif item_type == "food":
                self.player.inventory.add_food(item_name)
            elif item_type == "permanent":
                self.player.inventory.unlock(item_name)
                self.stats["permanent_items_found"] += 1

    def _apply_on_enter_effect(self, room):
        """
        Apply the 'on_enter' effect of a room.
        """
        if not room.effect:
            return

        if not room.effect.is_passive():
            room.effect.apply(self, room)

        # Check for rank-based events
        if hasattr(room, 'rank_events') and room.rank_events:
            current_rank = room.grid_position[0] if room.grid_position else 0
            if current_rank in room.rank_events:
                event = room.rank_events[current_rank]
                if not hasattr(room, f'event_{current_rank}_triggered'):
                    setattr(room, f'event_{current_rank}_triggered', True)
                    self._add_ui_event('show_message', text=event["description"])
                    room.items.append({
                        "type": "event_action",
                        "name": event["action"],
                        "event_effect": event["effect"]
                    })
    
    def _update_active_effects(self):
        """
        Scans all discovered rooms and updates the list of active passive effects.
        """
        self.active_effects = []
        for row in self.manor.grid:
            for room in row:
                if room and room.is_discovered and room.effect and room.effect.is_passive():
                    if room.effect not in self.active_effects:
                        self.active_effects.append(room.effect)

    def move_player(self, d_row: int, d_col: int) -> None:
        """Move the player in the specified direction."""
        from validation.validators import GameValidators

        if self.game_state != "playing":
            return

        current_room = self.manor.get_room(self.player.row, self.player.col)
        if not current_room:
            return

        direction = ""
        if d_row == -1: direction = "north"
        elif d_row == 1: direction = "south"
        elif d_col == -1: direction = "west"
        elif d_col == 1: direction = "east"

        print(f"\n--- DEBUG: MOVE PLAYER ---")
        print(f"Player at ({self.player.row}, {self.player.col}) in '{current_room.name}'")
        print(f"Attempting to move {direction}")

        if current_room.has_door(direction):
            door_level = current_room.get_door_level(direction)
            GameValidators.validate_door_level(door_level)

            new_row = self.player.row + d_row
            new_col = self.player.col + d_col

            GameValidators.validate_player_position(new_row, new_col, self.manor.GRID_ROWS, self.manor.GRID_COLS)

            destination_room = self.manor.get_room(new_row, new_col)
            
            print(f"Door level is: {door_level}")
            print(f"Keys before opening: {self.player.inventory.state['keys']}")

            result = self.player.inventory.try_open_door(door_level)
            print(f"try_open_door result: {result}")
            print(f"Keys after opening: {self.player.inventory.state['keys']}")

            if result == "OK":
                if door_level > 0:
                    print(f"Door level was > 0. Unlocking door.")
                    current_room.set_door_level(direction, 0)
                else:
                    print("Door level was 0. No unlock needed.")

                # Unlock the reciprocal door in the destination room to ensure two-way travel.
                if destination_room:
                    opposite_direction = {"north": "south", "south": "north", "east": "west", "west": "east"}[direction]
                    print(f"DEBUG: Destination room '{destination_room.name}' door '{opposite_direction}' level is {destination_room.get_door_level(opposite_direction)}")
                    if destination_room.get_door_level(opposite_direction) != 0:
                        print(f"Unlocking destination room '{destination_room.name}' door '{opposite_direction}'")
                        destination_room.set_door_level(opposite_direction, 0)
                        print(f"DEBUG: Destination room '{destination_room.name}' door '{opposite_direction}' level after unlock is {destination_room.get_door_level(opposite_direction)}")

                if destination_room is None:
                    self._update_active_effects()
                    self.new_room_pos = (new_row, new_col)
                    # --- NEW: Store entry direction ---
                    self.new_room_entry_direction = direction
                    # --- END NEW ---
                    self.game_state = "room_selection"
                    self.room_choices = self.manor.get_random_rooms(3, self.active_effects)
                    self._apply_on_draw_effects()
                    self.selected_room_index = 0
                else:
                    self.player.row = new_row
                    self.player.col = new_col
                    self.player.inventory.lose_step()
                    self.stats["steps_taken"] += 1
                    newly_entered_room = self.manor.get_room(new_row, new_col)
                    if newly_entered_room:
                        self._collect_items_in_room(newly_entered_room)
                        self._apply_on_enter_effect(newly_entered_room)
                        if self.shop.is_shop_room(newly_entered_room):
                            self.game_state = "shop"
                            self._add_ui_event('play_sound', name='shop')
                        else:
                            self._add_ui_event('play_sound', name='move')
                
                print(f"Final door level for '{current_room.name}' door '{direction}': {current_room.get_door_level(direction)}")
                if destination_room:
                    opposite_direction = {"north": "south", "south": "north", "east": "west", "west": "east"}[direction]
                    print(f"Final door level for '{destination_room.name}' door '{opposite_direction}': {destination_room.get_door_level(opposite_direction)}")

            else:
                print("Could not open door. Move failed.")
        else:
            print(f"No door in direction {direction}.")
        print(f"--- END DEBUG ---")


    def select_next_room(self):
        if self.game_state == "room_selection" and self.room_choices:
            self.selected_room_index = (self.selected_room_index + 1) % len(self.room_choices)

    def select_previous_room(self):
        if self.game_state == "room_selection" and self.room_choices:
            self.selected_room_index = (self.selected_room_index - 1) % len(self.room_choices)

    def confirm_room_selection(self):
        if self.game_state == "room_selection":
            if not self.room_choices:
                self.game_state = "playing"
                return
            chosen_room_data = self.room_choices[self.selected_room_index]
            if self.place_new_room(chosen_room_data):
                self.game_state = "playing"
            else:
                self.game_state = "playing"

    def reroll_room_choices(self):
        """Re-roll room choices if the player has a dice."""
        if self.game_state == "room_selection":
            if self.player.inventory.try_use_dice(1) == self.player.inventory.OK:
                self.room_choices = self.manor.get_random_rooms(3, self.active_effects)
                self._apply_on_draw_effects()
                self.selected_room_index = 0
                self._add_ui_event('show_message', text="You used a dice and re-rolled the rooms!")
            else:
                self._add_ui_event('show_message', text="You don't have any dice to use!")

    def select_next_food(self):
        if self.game_state == "food_selection" and self.player.inventory.state["food"]:
            self.selected_food_index = (self.selected_food_index + 1) % len(self.player.inventory.state["food"])

    def select_previous_food(self):
        if self.game_state == "food_selection" and self.player.inventory.state["food"]:
            self.selected_food_index = (self.selected_food_index - 1) % len(self.player.inventory.state["food"])

    def confirm_food_selection(self):
        if self.game_state == "food_selection" and self.player.inventory.state["food"]:
            food_name = self.player.inventory.state["food"][self.selected_food_index]
            result = self.player.inventory.eat(food_name)
            if result == self.player.inventory.OK:
                self.game_state = "playing"
                self.stats["food_eaten"] += 1
                self._add_ui_event('play_sound', name='eat')

    def start_food_selection(self):
        if self.game_state == "playing" and self.player.inventory.state["food"]:
            self.game_state = "food_selection"
            self.selected_food_index = 0

    def select_next_shop_item(self):
        if self.game_state == "shop":
            self.shop.select_next_item()

    def select_previous_shop_item(self):
        if self.game_state == "shop":
            self.shop.select_previous_item()

    def purchase_shop_item(self):
        if self.game_state == "shop":
            result = self.shop.purchase_item(self.player.inventory, self.shop.selected_item_index)
            if "Successfully" in result:
                self._add_ui_event('play_sound', name='shop')
                pass
            self._add_ui_event('show_message', text=result)
            return result
        return "Not in shop"

    def exit_shop(self):
        if self.game_state == "shop":
            self.game_state = "playing"

    def _check_no_progress(self):
        """Check if player has no possible moves - all adjacent doors are blocked or don't exist."""
        current_room = self.manor.get_room(self.player.row, self.player.col)
        if not current_room:
            return False

        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        for d_row, d_col in directions:
            new_row = self.player.row + d_row
            new_col = self.player.col + d_col

            if not (0 <= new_row < self.manor.GRID_ROWS and 0 <= new_col < self.manor.GRID_COLS):
                continue

            direction = ""
            if d_row == -1: direction = "north"
            elif d_row == 1: direction = "south"
            elif d_col == -1: direction = "west"
            elif d_col == 1: direction = "east"

            if current_room.has_door(direction):
                door_level = current_room.get_door_level(direction)
                # --- MODIFIED: Check if door is openable (Lvl 0) ---
                # This is a passive check, so we don't spend keys.
                # We check if we *could* move there.
                can_open = False
                if door_level == 0:
                    can_open = True
                elif door_level == 1:
                    can_open = self.player.inventory.has_keys(1) or self.player.inventory.has_perm("lockpick")
                elif door_level == 2:
                    can_open = self.player.inventory.has_keys(1)

                if can_open:
                # --- END MODIFIED ---
                    destination_room = self.manor.get_room(new_row, new_col)
                    if destination_room is None:
                        return False
                    else:
                        return False

        return True

    def place_new_room(self, chosen_room_data):
        if self.new_room_pos:
            row, col = self.new_room_pos
            gem_cost = chosen_room_data.get("gem_cost", 0)
            if self.player.inventory.state['gems'] >= gem_cost:
                self.player.inventory.state['gems'] -= gem_cost

                image_path = chosen_room_data['image_path']

                items = self._generate_room_items(chosen_room_data)

                new_room = Room(
                    name=chosen_room_data['name'],
                    image_path=image_path,
                    description=chosen_room_data.get('description', ''),
                    doors=copy.deepcopy(chosen_room_data.get('doors', {})),
                    items=items,
                    gem_cost=gem_cost,
                    rarity=chosen_room_data.get('rarity', 0),
                    color=chosen_room_data.get('color', 'blue'),
                    effect=create_effect(chosen_room_data.get('effect')),
                    placement_conditions=chosen_room_data.get('placement_conditions', [])
                )
                
                # --- MODIFIED: Pass entry direction to place_room ---
                self.manor.place_room(new_room, row, col, entry_direction=self.new_room_entry_direction)
                # --- END MODIFIED ---

                self.player.row = row
                self.player.col = col
                self.player.inventory.lose_step()
                self.stats["steps_taken"] += 1
                self.stats["rooms_explored"] += 1
                self._collect_items_in_room(new_room)
                self._apply_on_enter_effect(new_room)
                if self.shop.is_shop_room(new_room):
                    self.game_state = "shop"
                    self._add_ui_event('play_sound', name='shop')
                else:
                    self._add_ui_event('play_sound', name='door_open')
                self.new_room_pos = None
                return True
        return False

    def _generate_room_items(self, room_data):
        """Generate items for a room based on probabilistic rules."""
        print(f"DEBUG: Generating items for room: {room_data.get('name')}. Initial data: {room_data}")
        items = room_data.get('items', []).copy()

        room_name = room_data.get('name', '').lower()
        room_color = room_data.get('color', 'blue')

        gold_chance = 0.3
        gem_chance = 0.1
        key_chance = 0.2
        dice_chance = 0.15
        food_chance = 0.25

        if 'vault' in room_name:
            gold_chance = 0.8
            gem_chance = 0.4
        elif 'bedroom' in room_name or 'master' in room_name:
            gold_chance = 0.4
            key_chance = 0.3
        elif 'kitchen' in room_name:
            food_chance = 0.6
        elif 'library' in room_name or 'study' in room_name:
            dice_chance = 0.3
        elif room_color == 'yellow':
            gold_chance = 0.5
            gem_chance = 0.2
        
        permanents = self.player.inventory.state["permanents"]
        
        self._update_active_effects()
        for effect in self.active_effects:
            if effect.type == "increase_object_find_chance":
                gold_chance *= 1.3
                gem_chance *= 1.3
                key_chance *= 1.3
                dice_chance *= 1.3
                food_chance *= 1.3

        if permanents.get("lucky_rabbits_foot", False):
            gold_chance *= 1.5
            gem_chance *= 1.5
            key_chance *= 1.5
            dice_chance *= 1.5
            food_chance *= 1.5
        
        if permanents.get("metal_detector", False):
            gold_chance *= 2.0
            key_chance *= 2.0

        import random

        if random.random() < gold_chance:
            amount = random.choices([5, 10, 15, 20], weights=[40, 30, 20, 10])[0]
            items.append({"type": "gold", "amount": amount})

        if random.random() < gem_chance:
            amount = random.choices([1, 2], weights=[80, 20])[0]
            items.append({"type": "gems", "amount": amount})

        if random.random() < key_chance:
            amount = random.choices([1, 2], weights=[85, 15])[0]
            items.append({"type": "keys", "amount": amount})

        if random.random() < dice_chance:
            amount = random.choices([1, 2], weights=[90, 10])[0]
            items.append({"type": "dice", "amount": amount})

        if random.random() < food_chance:
            food_types = ["apple", "banana", "bread", "cheese"]
            food_name = random.choice(food_types)
            items.append({"type": "food", "name": food_name})

        print(f"DEBUG: Final items for room {room_data.get('name')}: {items}")
        return items

    def _check_achievements(self) -> None:
        """Check and unlock achievements based on current stats."""
        if not self.achievements["first_steps"] and self.stats["steps_taken"] >= 10:
            self.achievements["first_steps"] = True
            self._add_ui_event('show_message', text="Achievement Unlocked: First Steps!")
            self._add_ui_event('play_sound', name='achievement')

        if not self.achievements["explorer"] and self.stats["rooms_explored"] >= 5:
            self.achievements["explorer"] = True
            self._add_ui_event('show_message', text="Achievement Unlocked: Explorer!")
            self._add_ui_event('play_sound', name='achievement')

        if not self.achievements["treasure_hunter"] and self.stats["gold_collected"] >= 100:
            self.achievements["treasure_hunter"] = True
            self._add_ui_event('show_message', text="Achievement Unlocked: Treasure Hunter!")
            self._add_ui_event('play_sound', name='achievement')

        if not self.achievements["lucky_find"] and self.stats["permanent_items_found"] >= 3:
            self.achievements["lucky_find"] = True
            self._add_ui_event('show_message', text="Achievement Unlocked: Lucky Find!")
            self._add_ui_event('play_sound', name='achievement')

        if not self.achievements["survivor"] and self.player.inventory.state["steps"] < 10 and self.game_state == "playing":
            self.achievements["survivor"] = True
            self._add_ui_event('show_message', text="Achievement Unlocked: Survivor!")
            self._add_ui_event('play_sound', name='achievement')

        if not self.achievements["victorious"] and self.game_state == "win":
            self.achievements["victorious"] = True
            self._add_ui_event('show_message', text="Achievement Unlocked: Victorious!")
            self._add_ui_event('play_sound', name='achievement')

    def save_game(self, filename: str = "savegame.json") -> bool:
        """Save the current game state to a file."""
        import json
        try:
            active_effects_data = [effect.serialize() for effect in self.active_effects]
            
            self.save_data = {
                "game_state": self.game_state,
                "player": {
                    "row": self.player.row,
                    "col": self.player.col,
                    "inventory": self.player.inventory.state
                },
                "manor": self.manor.serialize(),
                "stats": self.stats,
                "achievements": self.achievements,
                "active_effects": active_effects_data
            }

            with open(filename, 'w') as f:
                json.dump(self.save_data, f, indent=2)
            return True
        except Exception as e:
            print(f"Save failed: {e}")
            return False

    def load_game(self, filename: str = "savegame.json") -> bool:
        """Load a game state from a file."""
        import json
        try:
            with open(filename, 'r') as f:
                self.save_data = json.load(f)

            self.game_state = self.save_data.get("game_state", "welcome")

            player_data = self.save_data.get("player", {})
            self.player.row = player_data.get("row", 8)
            self.player.col = player_data.get("col", 2)
            if "inventory" in player_data:
                self.player.inventory.state = player_data["inventory"]

            manor_data = self.save_data.get("manor", {})
            self.manor.deserialize(manor_data)

            self.stats = self.save_data.get("stats", self.stats)
            self.achievements = self.save_data.get("achievements", self.achievements)
            
            self.active_effects = [create_effect(data) for data in self.save_data.get("active_effects", []) if data]

            shop_data = self.save_data.get("shop", {})
            if hasattr(self.shop, 'deserialize'):
                self.shop.deserialize(shop_data)

            return True
        except FileNotFoundError:
            print(f"Save file {filename} not found")
            return False
        except Exception as e:
            print(f"Load failed: {e}")
            return False

    def get_achievement_progress(self) -> dict:
        """Get achievement progress information."""
        return {
            "first_steps": {"unlocked": self.achievements["first_steps"], "progress": min(self.stats["steps_taken"], 10), "max": 10},
            "explorer": {"unlocked": self.achievements["explorer"], "progress": min(self.stats["rooms_explored"], 5), "max": 5},
            "treasure_hunter": {"unlocked": self.achievements["treasure_hunter"], "progress": min(self.stats["gold_collected"], 100), "max": 100},
            "lucky_find": {"unlocked": self.achievements["lucky_find"], "progress": min(self.stats["permanent_items_found"], 3), "max": 3},
            "survivor": {"unlocked": self.achievements["survivor"], "progress": 1 if self.achievements["survivor"] else 0, "max": 1},
            "victorious": {"unlocked": self.achievements["victorious"], "progress": 1 if self.achievements["victorious"] else 0, "max": 1}
        }