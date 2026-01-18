"""Turtle drawing utilities for the XO project.

This module contains ONLY rendering and UI-adjacent helpers:
- drawing the grid, X/O marks, and conclusion line/text
- mapping mouse click coordinates -> (row, col)

Game rules and persistence live elsewhere.
"""

import turtle

BOARD_SIZE = 300  # Total board size in pixels (square)

def setup_screen():
    """Create and configure the turtle screen/window."""
    screen = turtle.Screen()
    screen.title("Tic Tac Toe")
    screen.setup(width=600, height=600)
    return screen

def clear_all_turtles():
    """Clear all turtle drawings from the screen"""
    for t in turtle.turtles():
        t.clear()
        t.hideturtle()


def draw_grid(size=3):
    """Draw an empty NxN grid and return the pen turtle used for drawing."""
    pen = turtle.Turtle()
    pen.speed(0)
    pen.color("black")
    pen.pensize(3)
    pen.hideturtle()
    
    cell_size = BOARD_SIZE / size
    half_board = BOARD_SIZE / 2
    
    # Draw horizontal lines
    for i in range(1, size):
        y = half_board - (i * cell_size)
        pen.penup()
        pen.goto(-half_board, y)
        pen.pendown()
        pen.goto(half_board, y)
    
    # Draw vertical lines
    for i in range(1, size):
        x = -half_board + (i * cell_size)
        pen.penup()
        pen.goto(x, half_board)
        pen.pendown()
        pen.goto(x, -half_board)
    
    return pen

def get_cell_from_click(x, y, size=3):
    """Convert click coordinates (x,y) to (row, col).

    Returns (None, None) when the click is outside the board bounds.
    """
    cell_size = BOARD_SIZE / size
    half_board = BOARD_SIZE / 2
    
    col = int((x + half_board) / cell_size)
    row = int((half_board - y) / cell_size)
    
    # Validate bounds
    if 0 <= row < size and 0 <= col < size:
        return row, col
    return None, None

def draw_move(row, col, player, pen, size=3):
    """Draw X or O in the specified cell."""
    cell_size = BOARD_SIZE / size
    half_board = BOARD_SIZE / 2
    
    x = -half_board + (col * cell_size) + (cell_size / 2)
    y = half_board - (row * cell_size) - (cell_size / 2)
    
    pen.penup()
    pen.goto(x, y - (cell_size / 4))
    pen.pendown()

    if player == "O":
        pen.circle(cell_size / 4)
    else:  # player == "X"
        pen.penup()
        pen.goto(x - (cell_size / 4), y - (cell_size / 4))
        pen.pendown()
        pen.goto(x + (cell_size / 4), y + (cell_size / 4))
        pen.penup()
        pen.goto(x - (cell_size / 4), y + (cell_size / 4))
        pen.pendown()
        pen.goto(x + (cell_size / 4), y - (cell_size / 4))
    pen.penup()


def draw_conclusion(winner, pen, size=3):
    """Draw the winner/tie text and (if winner) a strike-through line."""

    # draw a line through the winning combination
    if winner:
        winning_positions = winner[1]
        first_pos = winning_positions[0]
        last_pos = winning_positions[-1]

        cell_size = BOARD_SIZE / size
        half_board = BOARD_SIZE / 2
        
        # Calculate center positions
        center_start_x = -half_board + (first_pos[1] * cell_size) + (cell_size / 2)
        center_start_y = half_board - (first_pos[0] * cell_size) - (cell_size / 2)
        center_end_x = -half_board + (last_pos[1] * cell_size) + (cell_size / 2)
        center_end_y = half_board - (last_pos[0] * cell_size) - (cell_size / 2)
        
        # Determine direction and extend to edges
        offset = cell_size / 2
        
        # Horizontal line (same row)
        if first_pos[0] == last_pos[0]:
            start_x = center_start_x - offset
            start_y = center_start_y
            end_x = center_end_x + offset
            end_y = center_end_y
        # Vertical line (same column)
        elif first_pos[1] == last_pos[1]:
            start_x = center_start_x
            start_y = center_start_y + offset
            end_x = center_end_x
            end_y = center_end_y - offset
        # Diagonal (main diagonal or anti-diagonal)
        else:
            # Main diagonal (top-left to bottom-right)
            if first_pos[1] < last_pos[1]:
                start_x = center_start_x - offset * 0.7
                start_y = center_start_y + offset * 0.7
                end_x = center_end_x + offset * 0.7
                end_y = center_end_y - offset * 0.7
            # Anti-diagonal (top-right to bottom-left)
            else:
                start_x = center_start_x + offset * 0.7
                start_y = center_start_y + offset * 0.7
                end_x = center_end_x - offset * 0.7
                end_y = center_end_y - offset * 0.7
        
        pen.color("blue")
        pen.penup()
        pen.goto(start_x, start_y)
        pen.pendown()
        pen.pensize(10)
        pen.goto(end_x, end_y)
        pen.pensize(3)
        pen.penup()
    
    pen.penup()
    pen.goto(0, BOARD_SIZE / 2 + 20)
    pen.pendown()
    pen.color("red")
    pen.write(f"{winner[0]} wins!" if winner else "It's a draw!", align="center", font=("Arial", 24, "bold"))
    pen.penup()

def show_menu(screen):
    """Show the start menu and return (grid_size, mode).

    grid_size: 3 or 4
    mode: "1" (PvP), "2" (Random AI), "3" (Smart AI)
    """

    # Get grid size
    try:
        size_choice = screen.textinput(
            "Grid Size",
            "Choose grid size:\n1 = 3x3 (Tic-Tac-Toe)\n2 = 4x4 (Connect Four)",
        )
    except Exception as e:
        # When the window is closing, Tk may already be destroyed.
        if e.__class__.__name__ in {"TclError", "Terminator"}:
            return None, None
        raise
    grid_size = 4 if size_choice == "2" else 3
    
    # Get game mode
    try:
        mode_choice = screen.textinput(
            "Game Mode",
            "Choose mode:\n1 = Player vs Player\n2 = Player vs Random AI\n3 = Player vs Smart AI",
        )
    except Exception as e:
        if e.__class__.__name__ in {"TclError", "Terminator"}:
            return None, None
        raise
    
    return grid_size, mode_choice

def draw_replay_button(pen):
    """Draw an instruction prompt for replay (click to start a new game)."""
    pen.penup()
    pen.goto(0, -BOARD_SIZE / 2 - 50)
    pen.color("blue")
    pen.write("Click anywhere to play again", align="center", font=("Arial", 14, "bold"))
    pen.penup()

def clear_screen(pen):
    """Clear drawings made by a specific turtle pen."""
    pen.clear()
