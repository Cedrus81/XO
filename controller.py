"""Game controller / orchestration.

This module coordinates the three main concerns of the project:

- Game state: handled by `Board` (pure logic, no drawing)
- Rendering + input mapping: handled by `screen.py` (turtle drawing + coordinate mapping)
- Persistence: handled by `persistence.py` (pickle save/load + text history)

`GameController` owns the current session state and binds user inputs:
- Mouse click: play a move (and trigger AI move if enabled)
- Keys: `s` save, `l` load, `h` print history

The controller is intentionally UI-focused; the `Board` stays UI-agnostic.
"""

from pathlib import Path
from typing import Optional, Tuple

from board import Board
import screen as screen_module

from ai.ai_player import RandomAI
from ai.ai_smart import SmartAI

from persistence import append_history, load_pickle, make_paths, read_history, safe_name, save_pickle


def _count_moves(board: Board) -> int:
    """Count non-empty cells in the board grid."""
    return sum(1 for row in board.grid for cell in row if cell is not None)


def _rebuild_ai_from_mode(mode: str):
    """Factory for AI instance based on menu mode.

    Modes:
    - "1": player vs player (no AI)
    - "2": random AI (plays O)
    - "3": smart AI (plays O)
    """
    if mode == "2":
        return RandomAI(symbol="O")
    if mode == "3":
        return SmartAI(symbol="O")
    return None


class GameController:
    def __init__(self, screen, base_dir: Path):
        """Create a controller bound to a turtle `screen`.

        Parameters
        - screen: turtle Screen instance returned by `screen.setup_screen()`
        - base_dir: directory where save/history files are stored
        """
        self.screen = screen
        self.paths = make_paths(base_dir)

        self.board: Optional[Board] = None
        self.pen = None

        self.moves_made = 0
        self.winner = None
        self.game_over = False

        self.grid_size = 3
        self.game_mode = "1"  # 1=PVP, 2=RandomAI, 3=SmartAI
        self.ai_player = None

        self.player1_name = "Player 1"
        self.player2_name = "Player 2"

    # ---------- UI bindings ----------

    def bind_inputs(self) -> None:
        """Bind mouse + keyboard controls to the turtle screen.

        Note: the turtle window must be focused (clicked) for keypresses to register.
        """
        self.screen.onclick(self.on_click)
        self.screen.listen()
        self.screen.onkey(self.save_game, "s")
        self.screen.onkey(self.load_game, "l")
        self.screen.onkey(self.print_history, "h")

    # ---------- Game lifecycle ----------

    def start_new_game(self) -> None:
        """Start a new game: show menu, reset state, redraw board, re-bind inputs."""
        # Menu
        grid_size, mode = screen_module.show_menu(self.screen)
        if grid_size is None or mode is None:
            # Window is likely closing; abort quietly.
            return
        self.grid_size = grid_size
        self.game_mode = mode

        # Names
        self.player1_name = safe_name(
            self.screen.textinput("Player Name", "Enter Player 1 name (X):"),
            "Player 1",
        )

        if self.game_mode == "1":
            self.player2_name = safe_name(
                self.screen.textinput("Player Name", "Enter Player 2 name (O):"),
                "Player 2",
            )
        elif self.game_mode == "2":
            self.player2_name = "Random AI"
        elif self.game_mode == "3":
            self.player2_name = "Smart AI"
        else:
            self.player2_name = "Player 2"

        # State
        self.board = Board(size=self.grid_size)
        self.moves_made = 0
        self.winner = None
        self.game_over = False
        self.ai_player = _rebuild_ai_from_mode(self.game_mode)

        # Redraw
        if self.pen:
            self.pen.clear()
        screen_module.clear_all_turtles()
        self.pen = screen_module.draw_grid(size=self.grid_size)

        self.bind_inputs()

    # ---------- Helpers ----------

    def _winner_name_from_symbol(self, symbol: str) -> str:
        """Map winning symbol (X/O) to the configured player names."""
        if symbol == "X":
            return self.player1_name
        if symbol == "O":
            return self.player2_name
        return symbol

    def _redraw_from_board(self) -> None:
        """Redraw all existing marks from the current board state."""
        if not self.board:
            return
        for r in range(self.grid_size):
            for c in range(self.grid_size):
                symbol = self.board.grid[r][c]
                if symbol is not None:
                    screen_module.draw_move(r, c, symbol, self.pen, self.grid_size)

    def _finalize_game(self, result=None) -> None:
        """Handle end-of-game: draw conclusion, log history, lock game."""
        if result:  # We have a winner
            self.winner = result
            winner_name = self._winner_name_from_symbol(result[0])
        else:  # It's a draw
            winner_name = "Tie"
        
        screen_module.draw_conclusion(self.winner if result else None, self.pen, self.grid_size)
        screen_module.draw_replay_button(self.pen)
        append_history(
            self.paths.history_path,
            self.player1_name,
            self.player2_name,
            winner_name,
        )
        self.game_over = True

    # ---------- Input handlers ----------

    def on_click(self, x, y):
        """Mouse click handler.

        Translates click coordinates to a (row, col), applies move, checks end state,
        and triggers an AI move when enabled.
        """
        try:
            return self._on_click_impl(x, y)
        except Exception as e:
            # Ignore shutdown-related callback errors when the window is closing.
            # otherwise we will see ugly tracebacks on exit.
            # any other exception should be raised normally, as it is a real error that needs fixing.
            if e.__class__.__name__ in {"TclError", "Terminator"}:
                return
            raise

    def _on_click_impl(self, x, y):
        """Implementation for `on_click`; separated to allow safe shutdown handling."""
        if self.game_over:
            self.start_new_game()
            return

        if self.winner:
            return

        if not self.board:
            return

        row, col = screen_module.get_cell_from_click(x, y, size=self.grid_size)
        if row is None or col is None:
            return

        current_symbol = self.board.current_player

        if not self.board.make_move(row, col):
            print("Cell already occupied!")
            return

        screen_module.draw_move(row, col, current_symbol, self.pen, self.grid_size)
        self.moves_made += 1

        # Check for winner
        if self.moves_made >= (2 * self.grid_size - 1):
            result = self.board.check_winner()
            if result:
                print(f"Player {result[0]} wins!")
                self._finalize_game(result)
                return

        # Check for draw
        if self.moves_made == self.grid_size * self.grid_size:
            print("It's a draw!")
            self._finalize_game()
            return

        # AI move (if enabled)
        if self.ai_player and self.board.current_player == self.ai_player.symbol:
            self.make_ai_move()

    def make_ai_move(self) -> None:
        """Execute one AI move (if enabled), then check for win/draw."""
        if not self.board or not self.ai_player:
            return

        ai_move = self.ai_player.get_move(self.board)
        if not ai_move:
            return

        ai_row, ai_col = ai_move
        self.board.make_move(ai_row, ai_col)
        screen_module.draw_move(ai_row, ai_col, self.ai_player.symbol, self.pen, self.grid_size)
        self.moves_made += 1

        if self.moves_made >= (2 * self.grid_size - 1):
            result = self.board.check_winner()
            if result:
                print(f"{self.ai_player.name} wins!")
                self._finalize_game(result)
                return

        if self.moves_made == self.grid_size * self.grid_size and not self.winner:
            print("It's a draw!")
            self._finalize_game()

    # ---------- Game specific persistence, not to be confused with persistence.py ----------

    def save_game(self) -> None:
        """Save current game state to a pickle file (hotkey: `s`)."""
        if not self.board:
            return

        state = {
            "grid_size": self.grid_size,
            "mode": self.game_mode,
            "player1_name": self.player1_name,
            "player2_name": self.player2_name,
            "grid": self.board.grid,
            "current_player": self.board.current_player,
            "moves_made": self.moves_made,
            "winner": self.winner,
            "game_over": self.game_over,
        }
        save_pickle(self.paths.save_path, state)
        print(f"Saved game to {self.paths.save_path}")

    def load_game(self) -> None:
        """Load game state from a pickle file (hotkey: `l`) and redraw the board."""
        state = load_pickle(self.paths.save_path)
        if not state:
            print("No saved game found.")
            return

        self.grid_size = state.get("grid_size", 3)
        self.game_mode = state.get("mode", "1")

        self.player1_name = safe_name(state.get("player1_name", None), "Player 1")
        self.player2_name = safe_name(state.get("player2_name", None), "Player 2")

        self.board = Board(size=self.grid_size)
        self.board.grid = state.get("grid", self.board.grid)
        self.board.current_player = state.get("current_player", "X")

        self.moves_made = state.get("moves_made", _count_moves(self.board))
        self.winner = state.get("winner", None)

        game_over_val = state.get("game_over", False)
        self.game_over = game_over_val if isinstance(game_over_val, bool) else False

        self.ai_player = _rebuild_ai_from_mode(self.game_mode)

        if self.pen:
            self.pen.clear()
        screen_module.clear_all_turtles()
        self.pen = screen_module.draw_grid(size=self.grid_size)
        self._redraw_from_board()

        if self.winner:
            screen_module.draw_conclusion(self.winner, self.pen, self.grid_size)
            screen_module.draw_replay_button(self.pen)
            self.game_over = True

        self.bind_inputs()
        print(f"Loaded game from {self.paths.save_path}")

    def print_history(self) -> None:
        """Print the stored game history to the console (hotkey: `h`)."""
        content = read_history(self.paths.history_path)
        if not content:
            print("No game history yet.")
            return
        print("--- Game History (player1,player2,winner) ---")
        print(content)
