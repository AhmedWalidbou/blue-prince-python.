# 🏰 Blue Prince in Python

**A manor exploration game where you build the map one room at a time, written in Python and Pygame.**

![Python](https://img.shields.io/badge/python-3.10+-3776AB?logo=python&logoColor=white)
![Pygame](https://img.shields.io/badge/Pygame-2.6+-00A86B)

Behind each door, you choose one room out of three. Every step counts: reach the Antechamber at the top of a 5 × 9 grid before you run out of steps.

![The manor and the room selection screen](docs/screenshot.png)

Academic project, Master's in Intelligent Systems, Sorbonne Université (2025-2026). It is a student remake inspired by the video game *Blue Prince*.

## Features

- **Rooms drawn at random:** 32 rooms, weighted by rarity, with at least one free choice in every draw
- **Resources to manage:** steps, gold, gems, keys, dice and food
- **Five permanent tools:** lockpick, hammer, shovel, metal detector and lucky rabbit's foot
- **Locked doors, chests, lockers and digging spots**, with loot that depends on your tools
- **Room effects, a shop, achievements, and save and load**

## Run it

```bash
git clone https://github.com/AhmedWalidbou/blue-prince-python..git blue-prince
cd blue-prince
pip install -r requirements.txt
python src/main.py
```

Start the game from the project folder: the room file is read from there.

## Controls

| Key | Action |
|---|---|
| `Z` `Q` `S` `D` or arrows | Choose a direction |
| `Space` | Move, or open the door |
| `←` `→` then `Enter` | Pick a room, food or shop item |
| `D` during room selection | Draw again, for one die |
| `E` | Eat |
| `C` / `L` / `Shift` + `D` | Open a chest / open a locker / dig |
| `F5` / `F9` | Save / load |

## Architecture

The game logic never draws anything. It sends events ("play this sound", "show this message") that the interface reads on each frame.

```mermaid
flowchart LR
    IN[Input handler] --> GAME[Game<br/>rules and state]
    GAME --> MANOR[Manor<br/>grid and rooms]
    GAME --> INV[Inventory<br/>resources]
    GAME --> EFF[Room effects<br/>one class each]
    GAME --> LOOT[Loot and shop]
    GAME -- events --> UI[Renderer and screens]
```

| Folder in `src/` | Role |
|---|---|
| `game_logic/` | Rules, game states, saving, input |
| `manor/`, `room/` | Grid, room catalogue (`rooms.json`), doors |
| `inventory/`, `items/`, `loot/`, `shop/` | Resources and rewards |
| `effects/` | Abstract effect and its implementations |
| `interface/`, `utils/` | Display, fonts, images |
| `validation/` | Data checks |

The class diagram and design choices are in the [report](docs/Report.pdf) (in French).

## Known limits

- Opening a door that leads outside the grid stops the game with an error, for example going down from the starting room.
- The game starts with 100 keys, a test value: the rules plan for 0.
- No sound files are included, and the Study has no image.
- There are no automated tests.

## Authors

Ahmed Walid Bouanzoul, Wail Debz and Islem Rahim.

Room images come from the Blue Prince Fandom wiki and belong to their respective owners. This project is educational and not affiliated with the original game.
