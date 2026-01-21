import os
import json
import random
from src.room.room_class import Room
from src.loot.loot_generator import LootGenerator
from src.validation.validators import GameValidators
from src.effects.room_effects import create_effect
from typing import List, Dict, Any, Optional # Added Optional

class Manor:
    """Manages the 5x9 grid of rooms, holding the game's logical state."""
    def __init__(self, rows, cols, cell_size):
        self.GRID_ROWS = rows
        self.GRID_COLS = cols
        self.CELL_SIZE = cell_size 
        self.grid = [[None for _ in range(self.GRID_COLS)] for _ in range(self.GRID_ROWS)]
        self.room_catalog = []
        self._load_room_catalog()
        self._create_initial_rooms()

    def _load_room_catalog(self):
        """Loads the room definitions from the JSON file."""
        
        catalog_path = "src/room/rooms.json"

        GameValidators.validate_json_file(catalog_path)

        try:
            with open(catalog_path, 'r', encoding='utf-8') as f:
                self.room_catalog = json.load(f)
        except FileNotFoundError as e:
            raise FileNotFoundError(f"Room catalog not found at {catalog_path}") from e
        except json.JSONDecodeError as e:
            raise ValueError(f"Could not decode the room catalog JSON at {catalog_path}: {e}") from e
        except OSError as e:
            raise OSError(f"Error reading room catalog file at {catalog_path}: {e}") from e

        GameValidators.validate_room_catalog(self.room_catalog)

    def get_random_rooms(self, n=3, active_effects=None):
        """
        Returns a list of n random rooms from the catalog, respecting rarity,
        effects, and the 0-gem-cost guarantee.
        """
        if not self.room_catalog:
            return []

        if active_effects is None:
            active_effects = []

        all_rooms = []
        all_weights = []
        zero_gem_rooms = []
        zero_gem_weights = []

        for room_data in self.room_catalog:
            room_name = room_data.get("name", "").lower()
            if "entrance hall" in room_name or "antechamber" in room_name:
                continue

            rarity = room_data.get("rarity", 0)
            weight = 1 / (3 ** rarity)

            for effect in active_effects:
                if effect.type == "increase_green_room_chance" and room_data.get("color") == "green":
                    weight *= 2
                elif effect.type == "increase_red_room_chance" and room_data.get("color") == "red":
                    weight *= 2
            
            all_rooms.append(room_data)
            all_weights.append(weight)

            if room_data.get("gem_cost", 0) == 0:
                zero_gem_rooms.append(room_data)
                zero_gem_weights.append(weight)

        if not all_rooms:
            return []
        
        num_to_choose = min(n, len(all_rooms))
        chosen_rooms: List[Dict[str, Any]] = []

        if zero_gem_rooms:
            [guaranteed_room] = random.choices(
                zero_gem_rooms, weights=zero_gem_weights, k=1
            )
            chosen_rooms.append(guaranteed_room)
        else:
            print("Warning: No 0-gem rooms available in catalog to guarantee.")
            [guaranteed_room] = random.choices(
                all_rooms, weights=all_weights, k=1
            )
            chosen_rooms.append(guaranteed_room)

        while len(chosen_rooms) < num_to_choose:
            [chosen_room] = random.choices(
                all_rooms, weights=all_weights, k=1
            )
            if chosen_room not in chosen_rooms:
                chosen_rooms.append(chosen_room)

        random.shuffle(chosen_rooms)
        
        return chosen_rooms

    def _create_initial_rooms(self):
        """Creates and places the starting and ending rooms."""

        entrance_hall_img = "assets/images/rooms/rooms-1-12/enterance_hall.png"
        antechamber_img = "assets/images/rooms/rooms-37-46/antechamber.png"

        entrance_hall = Room(
            name="Entrance Hall",
            image_path=entrance_hall_img,
            doors={'north': {'exists': True, 'level': 0}, 'south': {'exists': False}, 'east': {'exists': True, 'level': 0}, 'west': {'exists': True, 'level': 0}}
        )
        entrance_hall.is_chosen = True
        entrance_hall.player_present = True
        
        antechamber = Room(
            name="Antechamber",
            image_path=antechamber_img,
            doors={'north': {'exists': False}, 'south': {'exists': True, 'level': 2}, 'east': {'exists': True, 'level': 2}, 'west': {'exists': True, 'level': 2}}
        )

        start_pos = (self.GRID_ROWS - 1, self.GRID_COLS // 2)
        self.place_room(entrance_hall, start_pos[0], start_pos[1])

        end_pos = (0, self.GRID_COLS // 2)
        self.place_room(antechamber, end_pos[0], end_pos[1], force_door_level=2)

    # --- MODIFIED: Added 'entry_direction' parameter ---
    def place_room(self, room: Room, row: int, col: int, force_door_level: Optional[int] = None, entry_direction: Optional[str] = None):
        """Places a room object onto the grid at a specific position."""
        if 0 <= row < self.GRID_ROWS and 0 <= col < self.GRID_COLS:
            reciprocal_direction: Optional[str] = None
            prev_room_coords: Optional[tuple] = None

            if entry_direction == "north":
                reciprocal_direction = "south"
                prev_room_coords = (row + 1, col)
            elif entry_direction == "south":
                reciprocal_direction = "north"
                prev_room_coords = (row - 1, col)
            elif entry_direction == "west":
                reciprocal_direction = "east"
                prev_room_coords = (row, col + 1)
            elif entry_direction == "east":
                reciprocal_direction = "west"
                prev_room_coords = (row, col - 1)

            # If the entry door doesn't exist in the new room's template, create it
            if reciprocal_direction and not room.doors.get(reciprocal_direction):
                room.doors[reciprocal_direction] = {'exists': True, 'level': 0}

            # Update the door of the room the player came from to create a two-way path
            if prev_room_coords:
                prev_room = self.get_room(prev_room_coords[0], prev_room_coords[1])
                if prev_room and entry_direction:
                    prev_room.doors[entry_direction] = {'exists': True, 'level': 0}

            for door_direction, door_properties in room.doors.items():
                if door_properties.get('exists'):
                    if force_door_level is not None:
                        door_properties['level'] = force_door_level
                    elif row == self.GRID_ROWS - 1:
                        door_properties['level'] = 0
                    elif row == 0:
                        door_properties['level'] = 2
                    else:
                        door_properties['level'] = 1
            
            # Ensure the reciprocal door is always open for two-way travel.
            if reciprocal_direction and reciprocal_direction in room.doors:
                room.doors[reciprocal_direction]['level'] = 0

            self._add_interactive_elements(room)

            self.grid[row][col] = room
            room.grid_position = (row, col)
            room.is_discovered = True
        else:
            print(f"Error: Position ({row}, {col}) is outside the grid bounds.")

    def _add_interactive_elements(self, room):
        """Add interactive elements to rooms based on their type and probability-based spawning."""
        room_name = room.name.lower()

        chest_base_prob = 0.0
        locker_base_prob = 0.0
        digging_base_prob = 0.0

        if any(keyword in room_name for keyword in ["vault", "bedroom", "study", "library", "workshop"]):
            chest_base_prob = 0.6
        elif "locker" in room_name or "vestiaire" in room_name:
            locker_base_prob = 1.0
        elif room.color == "green" or any(keyword in room_name for keyword in ["garden", "patio", "courtyard", "greenhouse"]):
            digging_base_prob = 0.5
        else:
            chest_base_prob = 0.15
            digging_base_prob = 0.1

        if random.random() < chest_base_prob:
            if "locker" in room_name or "vestiaire" in room_name:
                num_chests = random.choices([1, 2], weights=[70, 30])[0]
            else:
                num_chests = random.choices([1, 2], weights=[80, 20])[0]
            for _ in range(num_chests):
                room.add_chest()

        if random.random() < locker_base_prob:
            if "locker" in room_name or "vestiaire" in room_name:
                num_lockers = random.randint(2, 4)
            else:
                num_lockers = random.choices([1, 2], weights=[80, 20])[0]
            for _ in range(num_lockers):
                room.add_locker()

        if random.random() < digging_base_prob:
            if room.color == "green" or any(keyword in room_name for keyword in ["garden", "patio", "courtyard", "greenhouse"]):
                num_spots = random.choices([1, 2, 3], weights=[50, 30, 20])[0]
            else:
                num_spots = random.choices([1, 2], weights=[80, 20])[0]
            for _ in range(num_spots):
                room.add_digging_spot()

    def get_room(self, row, col):
        """Safely retrieves a room from the grid."""
        if 0 <= row < self.GRID_ROWS and 0 <= col < self.GRID_COLS:
            return self.grid[row][col]
        return None

    def disperse_items(self, item_type, amount):
        """
        Disperse a given amount of items of a given type into random rooms in the manor.
        """
        discovered_rooms = []
        for row in self.grid:
            for room in row:
                if room and room.is_discovered:
                    discovered_rooms.append(room)

        if not discovered_rooms:
            return

        for _ in range(amount):
            room_to_receive_item = random.choice(discovered_rooms)
            room_to_receive_item.items.append({"type": item_type})

    def add_room_to_catalog(self, room):
        """
        Adds a copy of the room to the room catalog.
        """
        room_data = room.serialize()
        room_data.pop("is_chosen", None)
        room_data.pop("player_present", None)
        room_data.pop("is_discovered", None)
        room_data.pop("grid_position", None)
        
        self.room_catalog.append(room_data)

    def serialize(self) -> dict:
        """Serialize the manor state for saving."""
        grid_data = []
        for row in range(self.GRID_ROWS):
            row_data = []
            for col in range(self.GRID_COLS):
                room = self.grid[row][col]
                if room:
                    row_data.append(room.serialize())
                else:
                    row_data.append(None)
            grid_data.append(row_data)

        return {
            "grid": grid_data,
            "room_catalog": self.room_catalog
        }

    def deserialize(self, data: dict) -> None:
        """Deserialize the manor state from saved data."""
        grid_data = data.get("grid", [])
        self.room_catalog = data.get("room_catalog", [])

        for row in range(min(len(grid_data), self.GRID_ROWS)):
            for col in range(min(len(grid_data[row]), self.GRID_COLS)):
                room_data = grid_data[row][col]
                if room_data:
                    room = Room(
                        name=room_data['name'],
                        image_path=room_data['image_path'],
                        description=room_data.get('description', ''),
                        doors=room_data.get('doors', {}),
                        items=room_data.get('items', []),
                        gem_cost=room_data.get('gem_cost', 0),
                        rarity=room_data.get('rarity', 0),
                        color=room_data.get('color', 'blue'),
                        effect=create_effect(room_data.get('effect')),
                        placement_conditions=room_data.get('placement_conditions', [])
                    )

                    room.is_discovered = room_data.get('is_discovered', False)
                    room.is_chosen = room_data.get('is_chosen', False)
                    room.player_present = room_data.get('player_present', False)
                    room.grid_position = (row, col)
                    room.chests = room_data.get('chests', [])
                    room.lockers = room_data.get('lockers', [])
                    room.digging_spots = room_data.get('digging_spots', [])

                    self.grid[row][col] = room