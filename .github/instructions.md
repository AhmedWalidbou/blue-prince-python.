# Blue Prince - AI Coding Agent Instructions

## Project Overview
Blue Prince is a Python/Pygame roguelike exploration game with procedural room generation. Players navigate a 5×9 manor grid, collect resources (steps, gold, gems, keys, dice), unlock doors, and reach the Antechamber to win. The codebase emphasizes modular architecture with clean separation between game logic, UI, inventory management, and validation.

## Architecture Overview

### Core Component Interaction
- **`interface/interface_class.py`** (Entry point): Coordinates game loop, receives input, delegates to renderer/ui_handler
- **`game_logic/game_class.py`** (State machine): Manages game state ("welcome", "playing", "room_selection", "shop", "game_over", "win"), game stats, achievements
- **`manor/manor_class.py`** (Spatial logic): 5×9 grid of Room objects, loads room catalog from `rooms.json`, provides room selection/placement
- **`player/player_class.py`**: Position (row, col), Inventory reference, health tracking
- **`inventory/inventory_class.py`** (Resource management): Immutable-style state dict (steps, gold, gems, keys, dice, permanents, food), returns status codes (OK, DEAD, FAIL_*)
- **`interface/renderer.py`** & **`ui_handler.py`**: Visual rendering and screen state management

### Data Flow
1. Input → `input_handler.handle_input()` → updates game state
2. `game.update()` → validates state, checks win/lose conditions, transitions states
3. Renderer/UI draws current state based on `game.game_state`
4. Inventory changes return status codes; game logic responds accordingly

## Critical Patterns

### State Management via Status Codes
The Inventory class returns string status codes instead of exceptions:
```python
# In inventory_class.py
result = inv.try_open_door(1)  # Returns: OK, FAIL_NOT_ENOUGH, FAIL_NEED_KEY_OR_LOCKPICK, etc.
if result == Inventory.OK:
    # Handle success
elif result == Inventory.DEAD:
    # Player dies (0 steps)
```
**Pattern**: Always check return values from inventory methods; update game state accordingly in `game_class.py`.

### Immutable-Style Inventory State
```python
# TypedDict structure (project_types.py):
class InventoryState(TypedDict):
    steps: int
    gold: int
    gems: int
    keys: int
    dice: int
    permanents: Permanents  # {"lockpick": bool, "hammer": bool, "shovel": bool}
    food: List[str]

# Usage:
inv.state["steps"]  # Direct access, but snapshot() creates copies for persistence
```
**Pattern**: Access via `inv.state` dict; call `inv.snapshot()` before saving to avoid reference mutation issues.

### Room Definition & Loading
- Rooms defined in `rooms.json`: name, image_path, doors (dict with level/exists for each direction), gem_cost, rarity, effects, placement_conditions
- `Manor._load_room_catalog()` loads and validates JSON; `Manor.get_random_rooms()` applies rarity/effect filtering
- Each room placed in grid becomes a Room instance with interactive elements (chests, lockers, digging_spots)
- **Key**: Room placement is random but constrained; room selection screen shows 3 choices before entering

### Game State Machine
Transitions: `welcome` → `playing` → (`room_selection` / `food_selection` / `shop` / `game_over` / `win`)
- Check `game.game_state` in renderer to determine what to draw
- State changes happen in `game.update()` or via input handlers
- **Pattern**: Never modify game_state directly from UI layer; request changes through input_handler

### Validation System
`validation/validators.py` provides static validation methods:
```python
GameValidators.validate_room_data(room_dict)  # Raises ValidationError
GameValidators.validate_inventory_state(inv_state)
GameValidators.validate_game_state(state_str)
```
**Pattern**: Call validators before using external data (loaded JSON, loaded saves); let ValidationError propagate or catch and handle gracefully.

## Testing & Running

### Run the Game
```powershell
python src/main.py
```

### Run Tests
```powershell
# All tests
pytest src/tests/

# Specific test file
pytest src/tests/test_inventory.py -v

# With coverage
pytest src/tests/ --cov=src --cov-report=html
```

### Test Structure
- Unit tests in `src/tests/test_*.py` (pytest framework)
- Mock imports: `from unittest.mock import Mock, patch`
- Setup/fixtures use `setup_method(self)` pattern
- **Key tests**: `test_game_logic.py` (state machine), `test_inventory.py` (resource flow), `test_integration.py` (end-to-end)

## File Organization & Key Dependencies

| File | Purpose | Key Dependencies |
|------|---------|------------------|
| `main.py` | Entry point, bootstraps Interface | interface_class.py |
| `game_class.py` | Game state machine, update logic | inventory, room, manor, shop, player |
| `manor_class.py` | 5×9 grid, room catalog loading | room_class.py, rooms.json, validators |
| `room_class.py` | Individual room logic, image loading | pygame, loot_generator |
| `inventory_class.py` | Resource state, status codes | constants.py, project_types.py |
| `interface_class.py` | UI coordinator, main loop | game_class, renderer, ui_handler, input_handler |
| `renderer.py` | Visual layout (grid, inventory sidebar) | pygame, game_class |
| `rooms.json` | Room definitions (catalog data) | loaded by manor_class |
| `validators.py` | Data integrity checks | Used throughout for external data validation |

## Common Modification Patterns

### Adding a New Game State
1. Add state string to game_state machine in `game_class.py`
2. Add transition logic in `game.update()`
3. Add rendering case in `interface_class.py` run() method
4. Add input handling in `input_handler.py`

### Adding Inventory Item/Resource
1. Add to `InventoryState` TypedDict in `project_types.py`
2. Initialize in `Inventory.__init__()` in `inventory_class.py`
3. Add getter/setter methods (e.g., `has_x()`, `add_x()`, `lose_x()`)
4. Return appropriate status codes
5. Add constant to `constants.py` (e.g., INITIAL_X)

### Adding a Permanent Item (Tool)
1. Add to `Permanents` TypedDict in `project_types.py` (e.g., `metal_detector: bool`)
2. Update `INITIAL_PERMANENTS` in `constants.py`
3. Add unlock logic in `Inventory.unlock(name)` and door-opening logic
4. Add to shop items in `shop_items.py` if purchasable

### Adding Room Effects/Interactions
1. Define effect dict in `rooms.json` under room entry
2. Load in `Room.__init__()` as `self.effect`
3. Apply effect in `game.update()` when player enters room (check `current_room.effect`)
4. Consider rank-based events (e.g., dining room rank 8 triggers dinner)

## Development Workflow
- **Branch**: `feature/inventory-system` (active development)
- **Configuration**: See `constants.py` for screen size (SCREEN_WIDTH, SCREEN_HEIGHT), grid dimensions, colors, UI layout constants
- **Assets**: Room images in `room/rooms-images/` subdirectories (bedrooms, green-rooms, shops, etc.)
- **Sound**: Managed via `ui_handler.play_sound(name)` (add files to assets if implementing new sounds)

## Conventions
- **Type hints**: Use TypedDict for complex dicts (project_types.py); use Optional for nullable values
- **Constants**: Define in `constants.py` (colors, sizes, initial values); reference via `from constants import *`
- **Error handling**: Inventory methods return status codes; validators raise ValidationError
- **Coordinate system**: Rooms indexed by (row, col) in manor grid (row 0 = top, col 0 = left)
- **Resource changes**: Always go through Inventory methods; never mutate state dict directly in external code
