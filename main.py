"""Entry point: run `python main.py` to play Dicebreak."""
import tkinter as tk
from game_ui import GameApp

if __name__ == "__main__":
    root = tk.Tk()
    GameApp(root)
    root.mainloop()
