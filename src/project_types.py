from typing import TypedDict, List

class Permanents(TypedDict):
    lockpick: bool
    hammer: bool
    shovel: bool
    metal_detector: bool
    lucky_rabbits_foot: bool

class InventoryState(TypedDict):
    steps: int
    gold: int
    gems: int
    keys: int
    dice: int
    permanents: Permanents
    food: List[str]
