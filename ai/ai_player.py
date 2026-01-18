"""Random AI player.

Provides a minimal AI that picks any valid empty cell uniformly at random.
Used for the project requirement: "AI chooses random positions".
"""

import random

class RandomAI:
    """AI player that makes random valid moves."""
    
    def __init__(self, symbol="O"):
        self.symbol = symbol
        self.name = "Random AI"
    
    def get_move(self, board):
        # search where the empty cells are, and pick one at random
        empty_cells = []
        for row in range(board.size):
            for col in range(board.size):
                if board.grid[row][col] is None:
                    empty_cells.append((row, col))
        
        if empty_cells:
            return random.choice(empty_cells)
        return None