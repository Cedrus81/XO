"""Pure game state and rules.

`Board` stores the NxN grid and implements the rules:
- applying moves
- switching turns
- detecting a winner (full row/col/diag)

No turtle / UI code should live here.
"""


class Board:
    def __init__(self, size=3):
        self.size = size
        self.grid = [[None for _ in range(size)] for _ in range(size)] # NxN grid initialized to None
        self.current_player = "X"
    
    def make_move(self, row, col):
        """Place the current player's mark at (row, col).

        Returns True if the move was applied, otherwise False.
        """
        if 0 <= row < self.size and 0 <= col < self.size:
            if self.grid[row][col] is None:
                self.grid[row][col] = self.current_player
                self.switch_player()
                return True
        return False
    
    def switch_player(self):
        """Toggle current_player between X and O."""
        self.current_player = "O" if self.current_player == "X" else "X"
    
    def check_winner(self):
        """Check whether the game has a winner.

        Returns:
        - (symbol, winning_positions) when there is a winner
            where winning_positions is a list of (row, col) tuples.
        - None when there is no winner.
        """
        grid = self.grid
        # Check rows
        for row_idx in range(self.size): 
            row = grid[row_idx]
            if all(cell == row[0] and cell is not None for cell in row):
                winning_positions = [(row_idx, col) for col in range(self.size)] 
                return row[0], winning_positions
        
        # Check columns
        for col in range(self.size):
            if all(grid[row][col] == grid[0][col] and grid[0][col] is not None for row in range(self.size)):
                winning_positions = [(row, col) for row in range(self.size)]
                return grid[0][col], winning_positions
        
        # Check diagonal
        if all(grid[i][i] == grid[0][0] and grid[0][0] is not None for i in range(self.size)):
            winning_positions = [(i, i) for i in range(self.size)]
            return grid[0][0], winning_positions
            
        # Check anti-diagonal
        if all(grid[i][self.size-1-i] == grid[0][self.size-1] and grid[0][self.size-1] is not None for i in range(self.size)):
            winning_positions = [(i, self.size-1-i) for i in range(self.size)]
            return grid[0][self.size-1], winning_positions
        
        return None