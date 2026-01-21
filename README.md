# Blue Prince

## Description
Blue Prince is a Python implementation of the popular board game "Blue Prince" using Pygame for the graphical interface. The game features a procedurally generated manor exploration experience where players navigate through rooms, collect items, and solve puzzles to reach the final goal.

## Features Implemented

### Core Gameplay
- **Movement System**: Navigate through a 5x9 grid manor using ZQSD keys
- **Room Discovery**: Procedurally generated room selection with strategic choices
- **Inventory Management**: Collect and manage various resources (steps, gold, gems, keys, dice)
- **Interactive Elements**: Chests, lockers, digging spots, and food items
- **Shop System**: Purchase items in yellow-colored rooms
- **Win/Lose Conditions**: Reach the Antechamber to win, or run out of steps/keys to lose

### Advanced Features
- **Permanent Items**: Unlock tools like lockpick, hammer, shovel, metal detector, and lucky rabbit's foot
- **Room Effects**: Special abilities that modify gameplay (gain/lose resources, disperse items, modify probabilities)
- **Achievements System**: Track player progress with unlockable achievements
- **Save/Load System**: Persist game state between sessions
- **Sound Effects**: Audio feedback for various game actions
- **Statistics Tracking**: Comprehensive gameplay metrics

### Technical Features
- **Modular Architecture**: Clean separation of concerns with dedicated modules
- **Comprehensive Testing**: Unit and integration tests covering all major functionality
- **Validation System**: Data integrity checks throughout the codebase
- **Error Handling**: Robust error management and user feedback
- **Performance Optimized**: Efficient rendering and game loop

## Installation

1. Clone the repository:
   ```
   git clone <repository-url>
   cd blue-prince-project
   ```

2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

## Usage

Run the game:
```
python src/main.py
```

### Controls
- **ZQSD**: Move player (North, West, South, East)
- **Space**: Confirm selection/Enter room
- **E**: Eat food (when available)
- **Escape**: Exit game
- **Arrow Keys**: Navigate menus and selections

### Game Rules
- Start with 70 steps, 2 gems, and no other resources
- Navigate the manor grid to discover rooms
- Collect items and use tools to access locked content
- Reach the Antechamber to win before running out of steps

## Project Structure

```
src/
├── main.py                 # Entry point
├── constants.py            # Game constants and configuration
├── project_types.py        # Type definitions
├── types.py               # Additional type hints
├── rooms.json             # Room definitions and data
├── game_logic/
│   ├── game_class.py      # Main game logic
│   └── input_handler.py   # Input processing
├── interface/
│   ├── interface_class.py # Main interface coordinator
│   ├── renderer.py        # Rendering system
│   └── ui_handler.py      # UI screens and menus
├── inventory/
│   └── inventory_class.py # Inventory management
├── player/
│   └── player_class.py    # Player representation
├── room/
│   └── room_class.py      # Room logic and state
├── manor/
│   └── manor_class.py     # Manor grid management
├── shop/
│   ├── shop_class.py      # Shop mechanics
│   └── shop_items.py      # Shop item definitions
├── loot/
│   └── loot_generator.py  # Random loot generation
├── effects/
│   └── effect_base.py     # Effect system
├── items/
│   └── item_base.py       # Item system
├── validation/
│   └── validators.py      # Data validation utilities
└── tests/                 # Comprehensive test suite
    ├── test_*.py         # Individual test modules
    └── test_integration.py # Integration tests
```

## Requirements Compliance

This implementation covers all required features from the project specification:

### Main Features (20 points target)
-  Quality interface and ease of use (4 points)
-  Movement and door opening (3 points)
-  Room selection and drawing (3 points)
-  Step management with food (1 point)
-  Win/lose conditions (1 point)
-  Gem spending for rooms (1 point)
-  Key spending for doors (1 point)
-  Dice spending for rerolls (1 point)
-  Random item generation (1 point)
-  Rarity-based room selection (1 point)
-  Random door lock levels (1 point)
-  Metal detector and lucky rabbit's foot effects (1 point)
-  Lockpick for level 1 doors (1 point)

### Advanced Features (Additional points)
-  Gold collection and shop purchases (1 point)
-  Shovel for digging (1 point)
-  Hammer for chests (1 point)
-  Random loot in containers (1 point)
-  Room effects (gain/lose resources) (1 point)
-  Room effects (resource dispersion) (1 point)
-  Room effects (probability modification) (1 point)
-  Room effects (catalog expansion) (1 point)
-  Additional permanent items (1 point)

## Testing

Run the test suite:
```
python -m pytest src/tests/
```

The project includes comprehensive testing covering:
- Unit tests for individual components
- Integration tests for full game flows
- Validation tests for data integrity
- Edge case coverage

## Documentation

### Code Documentation
All classes and methods include comprehensive docstrings following Python conventions. The codebase uses type hints throughout for better IDE support and code clarity.

### Architecture Decisions
- **Object-Oriented Design**: Extensive use of classes, inheritance, and abstraction
- **Separation of Concerns**: Clear module boundaries with single responsibilities
- **Data Validation**: Runtime checks ensure data integrity
- **Error Handling**: Graceful failure modes with user feedback

## Dependencies

- **pygame**: Graphics and input handling
- **pytest**: Testing framework (for development)

## Development

### Code Quality
- PEP 8 compliant formatting
- Comprehensive type hints
- Modular, maintainable architecture
- Extensive test coverage

### Version Control
Regular commits with descriptive messages track feature development and bug fixes.

## Authors

Ahmed Walid BOUANZOUL, Wail DEBZ, et Islem RAHIM.

## License

[Specify license if applicable]

## Acknowledgments

- Original game concept: Blue Prince board game
- Room images sourced from the Blue Prince Fandom wiki
- Pygame community for excellent documentation and examples
