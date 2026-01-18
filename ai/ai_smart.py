import math
import random
from typing import List, Optional, Tuple


# =============================================================================
# Smart AI Player - Decision Making Strategy
# =============================================================================
#
# This AI uses the MINIMAX algorithm with optimizations to play optimally.
# 
# DECISION PRIORITY (in order):
#
# 1. IMMEDIATE WIN CHECK
#    - If AI can win in one move, take it immediately.
#    - No need to calculate further - just win!
#
# 2. IMMEDIATE BLOCK CHECK  
#    - If opponent can win next turn, block them.
#    - Prevents instant loss without expensive computation.
#
# 3. MINIMAX SEARCH
#    - If no immediate win/block, use minimax to find the best move.
#    - Minimax is a game-theory algorithm that simulates ALL possible future games.
#
# HOW MINIMAX WORKS:
#    - Build a "game tree" of every possible move sequence to the end of the game.
#    - At each leaf (game over), assign a score:
#        * AI wins:  +100 (minus depth, so faster wins score higher)
#        * AI loses: -100 (plus depth, so slower losses score higher)  
#        * Draw:     0
#    - Work backwards up the tree:
#        * AI's turn (maximize): pick the move with HIGHEST score
#        * Opponent's turn (minimize): assume they pick LOWEST score
#    - The root gives us the best move assuming perfect play from both sides.
#
# BOARD SIZE STRATEGIES:
#
#    3x3 Board:
#    - Full minimax search (max_depth=9, covers entire game)
#    - Plays PERFECTLY - will never lose, wins if opponent makes any mistake
#    - Fast because 3x3 has only ~5,000 possible game states
#
#    4x4 Board:
#    - Depth-limited search up to 5-7 steps ahead (max-depth) - can't search the entire tree
#    - Uses HEURISTIC (educated guess) evaluation when depth limit reached (estimates who's winning)
#    - Uses ALPHA-BETA PRUNING: if we can already tell a branch won't be chosen, skip it
#    - Plays very well but not perfectly (might miss deeply hidden wins)
#
# ALPHA-BETA PRUNING:
#    - Optimization that skips exploring branches we know won't be chosen.
#    - Example: If we found a move that guarantees a draw, and we're now exploring
#      a branch where opponent can force a win, stop - we'll never pick that branch.
#    - Massively reduces the search complexity
#
# =============================================================================

class SmartAI:
    """Strategic AI.

    - For 3x3: full minimax (plays perfectly).
    - For 4x4: depth-limited minimax with alpha-beta pruning + line-based heuristic.

    Expects the board object to have:
      - board.size
      - board.grid (2D list of None/'X'/'O')
    """

    def __init__(self, symbol: str = "O", max_depth_4x4: int = 5):
        self.symbol = symbol
        self.name = "Smart AI"
        self._max_depth_4x4 = max_depth_4x4

    def get_move(self, board) -> Optional[Tuple[int, int]]:
        size = board.size
        grid = board.grid

        empties = self._empty_cells(grid, size)
        if not empties:
            return None

        opponent = "O" if self.symbol == "X" else "X"

        # If we can win now, do it.
        win_move = self._find_immediate_win(grid, size, self.symbol)
        if win_move is not None:
            return win_move

        # If opponent can win next, block it.
        block_move = self._find_immediate_win(grid, size, opponent)
        if block_move is not None:
            return block_move

        # Choose via minimax.
        if size == 3:
            return self._best_move_minimax(grid, size, self.symbol, opponent, max_depth=9)

        # size >= 4: depth-limited + heuristic
        empties_count = len(empties)
        # Late game: search a bit deeper.
        depth_boost = 0
        if empties_count <= 10:
            depth_boost += 1
        if empties_count <= 6:
            depth_boost += 1
        max_depth = min(self._max_depth_4x4 + depth_boost, 7)
        return self._best_move_minimax(grid, size, self.symbol, opponent, max_depth=max_depth)

    def _best_move_minimax(
        self,
        grid: List[List[Optional[str]]],
        size: int,
        me: str,
        them: str,
        max_depth: int,
    ) -> Tuple[int, int]:
        """Find the best move using minimax algorithm.
        
        Tries each possible move, simulates the game tree using _minimax,
        and returns the move with the highest score.
        """
        empties = self._empty_cells(grid, size)
        # Order moves to check center positions first (improves alpha-beta pruning)
        ordered = self._order_moves_center_first(empties, size)

        best_score = -math.inf
        best_moves: List[Tuple[int, int]] = []  # Track all moves with equal best score

        # Try each possible move and evaluate it
        for (row, col) in ordered:
            # Make the move temporarily
            grid[row][col] = me
            
            # Evaluate this move by simulating all future possibilities
            # Start with opponent's turn (is_maximizing=False)
            score = self._minimax(
                grid,
                size,
                depth=1,
                max_depth=max_depth,
                is_maximizing=False,  # Next turn is opponent's (minimizing)
                me=me,
                them=them,
                alpha=-math.inf,  # Alpha-beta pruning bounds
                beta=math.inf,
            )
            
            # Undo the move (backtrack)
            grid[row][col] = None

            # Track best moves found so far
            if score > best_score:
                best_score = score
                best_moves = [(row, col)]  # New best - reset list
            elif score == best_score:
                best_moves.append((row, col))  # Equally good - add to list

        # If multiple moves are equally good, pick randomly for variety
        return random.choice(best_moves) if best_moves else random.choice(empties)

    def _minimax(
        self,
        grid: List[List[Optional[str]]],
        size: int,
        depth: int,
        max_depth: int,
        is_maximizing: bool,
        me: str,
        them: str,
        alpha: float,
        beta: float,
    ) -> float:
        """Recursive minimax with alpha-beta pruning.
        
        Simulates the game tree, alternating between:
        - Maximizing (AI's turn): picks move with HIGHEST score
        - Minimizing (opponent's turn): picks move with LOWEST score
        
        Alpha-beta pruning skips branches that can't affect the outcome.
        
        Returns a score where:
        - Positive = good for AI (higher = better)
        - Negative = good for opponent
        - Zero = draw
        """
        
        # === TERMINAL STATE CHECKS ===
        
        # Check if someone won
        winner = self._winner_symbol(grid, size)
        if winner == me:
            # AI wins! Prefer faster wins (subtract depth)
            return 100 - depth
        if winner == them:
            # Opponent wins. Prefer slower losses (add depth, still negative)
            return depth - 100

        # Check for draw (board full, no winner)
        if not self._empty_cells(grid, size):
            return 0

        # Depth limit reached - estimate position using heuristic
        if depth >= max_depth:
            return self._heuristic(grid, size, me, them)

        # === RECURSIVE EXPLORATION ===
        
        empties = self._empty_cells(grid, size)
        ordered = self._order_moves_center_first(empties, size)

        if is_maximizing:
            # AI's turn: find the move that MAXIMIZES score
            best = -math.inf
            for (row, col) in ordered:
                grid[row][col] = me  # Try this move
                best = max(
                    best,
                    self._minimax(grid, size, depth + 1, max_depth, False, me, them, alpha=alpha, beta=beta),
                )
                grid[row][col] = None  # Undo move (backtrack)
                
                # Alpha-beta pruning: update alpha (best guaranteed score for maximizer)
                alpha = max(alpha, best)
                if alpha >= beta:
                    # Opponent won't allow this path - stop exploring
                    break
            return best

        # Opponent's turn: find the move that MINIMIZES score (worst for AI)
        best = math.inf
        for (row, col) in ordered:
            grid[row][col] = them  # Try opponent's move
            best = min(
                best,
                self._minimax(grid, size, depth + 1, max_depth, True, me, them, alpha=alpha, beta=beta),
            )
            grid[row][col] = None  # Undo move (backtrack)
            
            # Alpha-beta pruning: update beta (best guaranteed score for minimizer)
            beta = min(beta, best)
            if alpha >= beta:
                # AI has a better path elsewhere - stop exploring
                break
        return best

    def _heuristic(self, grid: List[List[Optional[str]]], size: int, me: str, them: str) -> float:
        """Estimate position value when depth limit is reached.
        
        Used for 4x4 games where full search is too expensive.
        Evaluates based on:
        - Lines close to winning (high value)
        - Lines close to losing (negative value)
        - Center control (small bonus)
        
        Returns a score between roughly -100 and +100.
        """
        score = 0.0
        lines = self._all_lines(grid, size)  # All rows, cols, diagonals

        for line in lines:
            me_count = sum(1 for c in line if c == me)
            them_count = sum(1 for c in line if c == them)
            
            # Skip "blocked" lines (both players have pieces - can't win here)
            if me_count > 0 and them_count > 0:
                continue

            # === Evaluate AI's potential in this line ===
            if them_count == 0:  # Line is open for AI
                if me_count == size - 1:
                    score += 60   # One move from winning!
                elif me_count == size - 2:
                    score += 12   # Two moves from winning
                elif me_count > 0:
                    score += (me_count * me_count)  # General progress

            # === Evaluate opponent's threat in this line ===
            if me_count == 0:  # Line is open for opponent
                if them_count == size - 1:
                    score -= 70   # Opponent one move from winning (urgent!)
                elif them_count == size - 2:
                    score -= 14   # Opponent building threat
                elif them_count > 0:
                    score -= (them_count * them_count)  # General threat

        # Slight center preference (strategically valuable positions)
        centers = self._center_cells(size)
        for (r, c) in centers:
            if grid[r][c] == me:
                score += 0.5
            elif grid[r][c] == them:
                score -= 0.5

        return score

    def _winner_symbol(self, grid: List[List[Optional[str]]], size: int) -> Optional[str]:
        # Rows
        for r in range(size):
            if grid[r][0] is not None and all(grid[r][c] == grid[r][0] for c in range(size)):
                return grid[r][0]

        # Cols
        for c in range(size):
            if grid[0][c] is not None and all(grid[r][c] == grid[0][c] for r in range(size)):
                return grid[0][c]

        # Main diag
        if grid[0][0] is not None and all(grid[i][i] == grid[0][0] for i in range(size)):
            return grid[0][0]

        # Anti diag
        if grid[0][size - 1] is not None and all(grid[i][size - 1 - i] == grid[0][size - 1] for i in range(size)):
            return grid[0][size - 1]

        return None

    def _find_immediate_win(self, grid: List[List[Optional[str]]], size: int, symbol: str) -> Optional[Tuple[int, int]]:
        for (r, c) in self._empty_cells(grid, size):
            grid[r][c] = symbol
            if self._winner_symbol(grid, size) == symbol:
                grid[r][c] = None
                return (r, c)
            grid[r][c] = None
        return None

    def _empty_cells(self, grid: List[List[Optional[str]]], size: int) -> List[Tuple[int, int]]:
        empties: List[Tuple[int, int]] = []
        for r in range(size):
            for c in range(size):
                if grid[r][c] is None:
                    empties.append((r, c))
        return empties

    def _order_moves_center_first(self, moves: List[Tuple[int, int]], size: int) -> List[Tuple[int, int]]:
        centers = self._center_cells(size)
        center_set = set(centers)
        center_moves = [m for m in moves if m in center_set]
        other_moves = [m for m in moves if m not in center_set]

        def dist_to_nearest_center(move: Tuple[int, int]) -> float:
            r, c = move
            return min(abs(r - cr) + abs(c - cc) for (cr, cc) in centers)

        other_moves.sort(key=dist_to_nearest_center)
        return center_moves + other_moves

    def _center_cells(self, size: int) -> List[Tuple[int, int]]:
        if size % 2 == 1:
            mid = size // 2
            return [(mid, mid)]
        hi = size // 2
        lo = hi - 1
        return [(lo, lo), (lo, hi), (hi, lo), (hi, hi)]

    def _all_lines(self, grid: List[List[Optional[str]]], size: int) -> List[List[Optional[str]]]:
        lines: List[List[Optional[str]]] = []

        for r in range(size):
            lines.append([grid[r][c] for c in range(size)])
        for c in range(size):
            lines.append([grid[r][c] for r in range(size)])

        lines.append([grid[i][i] for i in range(size)])
        lines.append([grid[i][size - 1 - i] for i in range(size)])

        return lines
