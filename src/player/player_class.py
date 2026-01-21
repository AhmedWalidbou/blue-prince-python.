from src.inventory.inventory_class import Inventory

class Player:
    """Represents the player on the manor grid."""

    def __init__(self, start_pos, cell_size):
        self.row, self.col = start_pos
        self.cell_size = cell_size
        self.inventory = Inventory()