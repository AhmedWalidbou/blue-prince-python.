from typing import Optional, Dict, Any
# --- MODIFIED: Absolute imports ---
from src.constants import (
    INITIAL_STEPS,
    INITIAL_GOLD,
    INITIAL_GEMS,
    INITIAL_KEYS,
    INITIAL_DICE,
    INITIAL_PERMANENTS,
    FOOD_VALUES,
    DOOR_LEVEL_UNLOCK_COST,
)
from src.project_types import InventoryState, Permanents


class Inventory:
    OK = "OK"
    DEAD = "DEAD"
    FAIL_NOT_ENOUGH = "FAIL_NOT_ENOUGH"
    FAIL_NO_KEY = "FAIL_NO_KEY"
    FAIL_NO_DICE = "FAIL_NO_DICE"
    FAIL_NO_SHOVEL = "FAIL_NO_SHOVEL"
    FAIL_NEED_KEY_OR_LOCKPICK = "FAIL_NEED_KEY_OR_LOCKPICK"

    def __init__(self, state: Optional[InventoryState] = None):
        if state is None:
            state = InventoryState(
                steps=INITIAL_STEPS,
                gold=INITIAL_GOLD,
                gems=INITIAL_GEMS,
                keys=INITIAL_KEYS,
                dice=INITIAL_DICE,
                permanents=INITIAL_PERMANENTS.copy(),
                food=[]
            )
        self.state: InventoryState = state

    def snapshot(self) -> InventoryState:
        return InventoryState(
            steps=self.state["steps"],
            gold=self.state["gold"],
            gems=self.state["gems"],
            keys=self.state["keys"],
            dice=self.state["dice"],
            permanents=self.state["permanents"].copy(),
            food=list(self.state["food"])
        )

    def is_alive(self) -> bool:
        return self.state["steps"] > 0

    def has_keys(self, n: int = 1) -> bool:
        return self.state["keys"] >= n

    def has_gems(self, n: int = 1) -> bool:
        return self.state["gems"] >= n

    def has_dice(self, n: int = 1) -> bool:
        return self.state["dice"] >= n

    def has_perm(self, name: str) -> bool:
        return bool(self.state["permanents"].get(name, False))

    def gain_steps(self, n: int) -> None:
        if n > 0:
            self.state["steps"] += n

    def lose_step(self) -> str:
        if self.state["steps"] <= 0:
            return self.DEAD
        self.state["steps"] -= 1
        return self.DEAD if self.state["steps"] == 0 else self.OK

    def add_gold(self, n: int) -> None:
        if n > 0:
            self.state["gold"] += n

    def add_gems(self, n: int) -> None:
        if n > 0:
            self.state["gems"] += n

    def add_keys(self, n: int) -> None:
        if n > 0:
            self.state["keys"] += n

    def add_dice(self, n: int) -> None:
        if n > 0:
            self.state["dice"] += n

    def add_food(self, food_name: str) -> None:
        self.state["food"].append(food_name)

    def unlock(self, name: str) -> None:
        if name in self.state["permanents"]:
            self.state["permanents"][name] = True
        else:
            print(f"Warning: Tried to unlock unknown permanent item: {name}")

    def try_spend_keys(self, n: int = 1) -> str:
        if n <= 0:
            return self.OK
        if self.state["keys"] >= n:
            self.state["keys"] -= n
            return self.OK
        return self.FAIL_NO_KEY

    def try_spend_gems(self, n: int) -> str:
        if n <= 0:
            return self.OK
        if self.state["gems"] >= n:
            self.state["gems"] -= n
            return self.OK
        return self.FAIL_NOT_ENOUGH

    def try_use_dice(self, n: int = 1) -> str:
        if n <= 0:
            return self.OK
        if self.state["dice"] >= n:
            self.state["dice"] -= n
            return self.OK
        return self.FAIL_NO_DICE

    def eat(self, food_name: str) -> str:
        if food_name not in self.state["food"]:
            return self.FAIL_NOT_ENOUGH
        
        gain = FOOD_VALUES.get(food_name)
        if gain is None:
            return self.FAIL_NOT_ENOUGH
            
        self.state["food"].remove(food_name)
        self.gain_steps(gain)
        return self.OK

    def try_open_door(self, level: int) -> str:
        rule = DOOR_LEVEL_UNLOCK_COST.get(level)
        if rule is None:
            return self.OK
        if rule == "key_or_lockpick":
            if self.has_perm("lockpick"):
                return self.OK
            return self.try_spend_keys(1)
        if rule == "key_only":
            return self.try_spend_keys(1)
        return self.OK

    def try_pay_room_cost(self, cost: int) -> str:
        return self.try_spend_gems(cost)

    def try_reroll(self) -> str:
        return self.try_use_dice(1)

    def try_open_chest(self) -> str:
        if self.has_perm("hammer"):
            return self.OK
        return self.try_spend_keys(1)

    def try_open_locker(self) -> str:
        return self.try_spend_keys(1)

    def try_dig(self) -> str:
        if self.has_perm("shovel"):
            return self.OK
        return self.FAIL_NO_SHOVEL

    def to_dict(self) -> Dict[str, Any]:
        return {
            "steps": self.state["steps"],
            "gold": self.state["gold"],
            "gems": self.state["gems"],
            "keys": self.state["keys"],
            "dice": self.state["dice"],
            "permanents": dict(self.state["permanents"]),
            "food": self.state["food"],
        }

    def __str__(self) -> str:
        return (
            f'steps={self.state["steps"]} '
            f'gold={self.state["gold"]} '
            f'gems={self.state["gems"]} '
            f'keys={self.state["keys"]} '
            f'dice={self.state["dice"]} '
            f'perms={self.state["permanents"]} '
            f'food={self.state["food"]}'
        )
