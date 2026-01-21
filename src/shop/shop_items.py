"""
Shop items and pricing for yellow rooms.
"""

SHOP_ITEMS = [
    {
        "name": "Gem",
        "type": "gems",
        "cost": 5,  # gold cost
        "amount": 1,
        "description": "A precious gem worth 1 gem"
    },
    {
        "name": "Key",
        "type": "keys",
        "cost": 3,
        "amount": 1,
        "description": "A key for unlocking doors"
    },
    {
        "name": "Dice",
        "type": "dice",
        "cost": 4,
        "amount": 1,
        "description": "A die for rerolling rooms"
    },
    {
        "name": "Apple",
        "type": "food",
        "cost": 2,
        "amount": 1,
        "description": "Restores 2 steps" # MODIFIED: Was 5
    },
    {
        "name": "Banana",
        "type": "food",
        "cost": 3,
        "amount": 1,
        "description": "Restores 3 steps" # MODIFIED: Was 10
    },
    {
        "name": "Cake",
        "type": "food",
        "cost": 8,
        "amount": 1,
        "description": "Restores 10 steps" # MODIFIED: Was 20
    },
    {
        "name": "Sandwich",
        "type": "food",
        "cost": 5,
        "amount": 1,
        "description": "Restores 15 steps"
    },
    {
        "name": "Lockpick",
        "type": "permanent",
        "cost": 15,
        "amount": 1,
        "description": "Unlocks doors without keys"
    },
    {
        "name": "Shovel",
        "type": "permanent",
        "cost": 12,
        "amount": 1,
        "description": "Dig without losing steps"
    },
    {
        "name": "Hammer",
        "type": "permanent",
        "cost": 10,
        "amount": 1,
        "description": "Open chests without keys"
    },
    {
        "name": "Metal Detector",
        "type": "permanent",
        "cost": 20,
        "amount": 1,
        # --- MODIFIED: Corrected description ---
        "description": "Increases chance of gold/keys"
    },
    {
        "name": "Lucky Rabbit's Foot",
        "type": "permanent",
        "cost": 25,
        "amount": 1,
        # --- MODIFIED: Corrected description ---
        "description": "Increases chance of all items"
    }
]