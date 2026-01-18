from pathlib import Path

import screen as screen_module
from controller import GameController


def main() -> None:
    # Initialize an empty screen
    screen = screen_module.setup_screen() 
    # set up the game controller, it the coordinates the 3 major components of this project:
    # 1. screen (UI)
    # 2. controller (game logic + flow)
    # 3. persistence (file I/O)
    controller = GameController(screen=screen, base_dir=Path(__file__).parent) 

    # start a new game (prompt the menu)
    controller.start_new_game()
    # start the keyboard/mouse listeners
    controller.bind_inputs()

    screen.mainloop()


if __name__ == "__main__":
    main()
