"""Tkinter interface for Dicebreak.

Layout (top to bottom): enemy stats, [your die | battle log | enemy die],
player stats, action buttons.
"""
import tkinter as tk
from tkinter import font as tkfont

from actions import Attack
from battle import Battle
from dice import Dice
from fighters import Player, ENEMIES
from guide_text import GUIDE

BG = "#1e1e2e"
PANEL_W, PANEL_H = 740, 100
TYPE_COLORS = {"Slash": "#c0392b", "Pierce": "#8e44ad", "Blunt": "#a0642d"}
DEFENSE_COLORS = {"Guard": "#2874a6", "Evade": "#1e8449"}


def pick_font(candidates, fallback):
    """First installed font from candidates (needed so the symbols draw)."""
    try:
        installed = set(tkfont.families())
    except Exception:
        return fallback
    for name in candidates:
        if name in installed:
            return name
    return fallback


class GameApp:
    def __init__(self, root):
        self.root = root
        root.title("Dicebreak")
        root.configure(bg=BG)
        root.resizable(False, False)
        self.symbol_font = pick_font(["Segoe UI Symbol", "DejaVu Sans", "Arial Unicode MS",
                                      "Apple Symbols", "Noto Sans Symbols2"], "Arial")
        self.emoji_font = pick_font(["Segoe UI Emoji", "Apple Color Emoji", "Noto Color Emoji"],
                                    self.symbol_font)
        self.battle = None
        self.difficulty = "Goblin"

        # --- enemy stats (top) ---
        self.enemy_panel = tk.Canvas(root, width=PANEL_W, height=PANEL_H, bg=BG, highlightthickness=0)
        self.enemy_panel.pack(padx=10, pady=(8, 0))

        # --- status line + opponent choice ---
        bar = tk.Frame(root, bg=BG)
        bar.pack(fill="x", padx=14)
        self.status = tk.Label(bar, font=("Arial", 12, "bold"), bg=BG, fg="white", anchor="w")
        self.status.pack(side="left")
        tk.Button(bar, text="? How to Play", command=self.show_guide).pack(side="right")
        self.diff_buttons = {}
        for name in reversed(list(ENEMIES)):
            b = tk.Button(bar, text=f"{ENEMIES[name].SYMBOL} {name}", font=(self.emoji_font, 10),
                          command=lambda n=name: self.start_match(n))
            b.pack(side="right", padx=2)
            self.diff_buttons[name] = b
        tk.Label(bar, text="New game vs:", bg=BG, fg="#a6adc8", font=("Arial", 9)).pack(side="right", padx=4)

        # --- middle row: your die | battle log | enemy die ---
        mid = tk.Frame(root, bg=BG)
        mid.pack(padx=10, pady=4)
        self.player_die = tk.Canvas(mid, width=120, height=170, bg="#11111b", highlightthickness=0)
        self.player_die.pack(side="left")
        self.log = tk.Text(mid, width=60, height=10, state="disabled", bg="#11111b",
                           fg="#cdd6f4", font=(self.symbol_font, 10), wrap="word", padx=8, pady=4)
        self.log.pack(side="left", padx=6)
        self.enemy_die = tk.Canvas(mid, width=120, height=170, bg="#11111b", highlightthickness=0)
        self.enemy_die.pack(side="left")
        for tag, opts in (("header", {"foreground": "#89b4fa", "font": (self.symbol_font, 10, "bold")}),
                          ("outcome", {"foreground": "#f9e2af"}),
                          ("alert", {"foreground": "#fab387", "font": (self.symbol_font, 10, "bold")}),
                          ("effect", {"foreground": "#a6e3a1"}),
                          ("final", {"foreground": "#ffffff", "font": (self.symbol_font, 12, "bold")})):
            self.log.tag_configure(tag, **opts)

        # --- player stats (below) ---
        self.player_panel = tk.Canvas(root, width=PANEL_W, height=PANEL_H, bg=BG, highlightthickness=0)
        self.player_panel.pack(padx=10)

        # --- action buttons: one column per attack type, defenses in the 4th ---
        grid = tk.Frame(root, bg=BG)
        grid.pack(pady=(2, 10))
        self.buttons = {}
        self._build_buttons(grid)
        self.start_match(self.difficulty)

    def _build_buttons(self, grid):
        actions = Battle(Player(), ENEMIES["Knight"]()).actions
        columns = {"Slash": actions[0:3], "Pierce": actions[3:6], "Blunt": actions[6:9],
                   "Defense": actions[9:11]}
        for c, (title, acts) in enumerate(columns.items()):
            color = TYPE_COLORS.get(title, "#34495e")
            tk.Label(grid, text=title.upper(), bg=color, fg="white",
                     font=("Arial", 9, "bold")).grid(row=0, column=c, sticky="we", padx=3, pady=(0, 2))
            for r, act in enumerate(acts, start=1):
                shade = TYPE_COLORS[act.attack_type()] if isinstance(act, Attack) else DEFENSE_COLORS[act.name]
                b = tk.Button(grid, width=23, height=3, bg=shade, fg="white", wraplength=165,
                              font=("Arial", 9, "bold"), command=lambda n=act.name: self.on_choice(n))
                b.grid(row=r, column=c, padx=3, pady=2)
                self.buttons[act.name] = (b, act)
        # spare cell under the defenses: used when the player is Broken
        self.skip_btn = tk.Button(grid, width=23, height=3, bg="#7f8c8d", fg="white", wraplength=165,
                                  font=("Arial", 9, "bold"), text="Broken: skip turn",
                                  command=self.on_skip, state="disabled")
        self.skip_btn.grid(row=3, column=3, padx=3, pady=2)

    # ---------- game flow ----------
    def start_match(self, difficulty):
        self.difficulty = difficulty
        enemy = ENEMIES[difficulty]()
        self.battle = Battle(Player("You"), enemy)
        for name, btn in self.diff_buttons.items():
            btn.config(relief="sunken" if name == difficulty else "raised")
        self.write_log([f"{enemy.SYMBOL} A {enemy.name} appears! Pick an action - it picks at the same time.",
                        "Not sure how to play? Click '? How to Play'."], clear=True)
        self.refresh()

    def on_choice(self, name):
        action = next(a for a in self.battle.actions if a.name == name)
        self.battle.player.set_choice(action)
        self.play()

    def on_skip(self):
        if self.battle.player.is_broken() and not self.battle.is_over():
            self.play()

    def play(self):
        self.write_log(self.battle.play_round())
        if self.battle.is_over():
            self.write_log([f"{self.battle.winner_text()}  Pick an opponent to play again."])
        self.refresh()

    # ---------- drawing ----------
    def refresh(self):
        b = self.battle
        self.draw_panel(self.enemy_panel, b.enemy)
        self.draw_panel(self.player_panel, b.player)
        self.draw_die(self.player_die, b.player)
        self.draw_die(self.enemy_die, b.enemy)
        over, broken = b.is_over(), b.player.is_broken()
        if over:
            self.status.config(text=b.winner_text())
        elif broken:
            self.status.config(text="You are BROKEN - skip your turn")
        elif b.enemy.is_broken():
            self.status.config(text=f"{b.enemy.name} is BROKEN - free 1.5x hits!")
        else:
            self.status.config(text="Choose your action")
        for name, (btn, act) in self.buttons.items():
            ok = (not over) and (not broken) and b.player.can_afford(act)
            cost = f"{act.sp_cost} SP" if act.sp_cost else "Free"
            btn.config(state="normal" if ok else "disabled",
                       text=f"{act.name} · {cost}\n{act.short}")
        self.skip_btn.config(state="normal" if (broken and not over) else "disabled")

    def draw_panel(self, c, f):
        c.delete("all")
        pal = f.palette
        c.create_text(10, 3, text=f.SYMBOL, anchor="nw", fill="white", font=(self.emoji_font, 15))
        c.create_text(46, 4, text=f.name.upper(), anchor="nw", fill="white", font=("Arial", 13, "bold"))
        if f.is_broken():
            c.create_text(170, 6, text="BROKEN", anchor="nw", fill="#f1c40f", font=("Arial", 12, "bold"))
        self.bar(c, 10, 34, f.get_hp(), f.MAX_HP, pal["hp"], f"HP {f.get_hp()}/{f.MAX_HP}")
        self.bar(c, 385, 34, f.get_poise(), f.MAX_POISE, pal["poise"],
                 f"Poise {f.get_poise()}/{f.MAX_POISE}", text_color="black")
        c.create_text(10, 80, text="SP", anchor="w", fill="white", font=("Arial", 10, "bold"))
        for i in range(f.MAX_SP):
            filled = i < f.get_sp()
            c.create_oval(40 + i * 24, 70, 58 + i * 24, 88, outline="white",
                          fill=pal["sp"] if filled else "#2a2a3c")
        c.create_text(40 + f.MAX_SP * 24 + 8, 80, text=f"{f.get_sp()}/{f.MAX_SP}", anchor="w",
                      fill="#a6adc8", font=("Arial", 9))
        if f.get_roll_bonus():
            c.create_text(PANEL_W - 10, 80, text=f"Next roll +{f.get_roll_bonus()}", anchor="e",
                          fill="#a6e3a1", font=("Arial", 10, "bold"))

    def draw_die(self, c, f):
        """Big die card: who rolled, the die face, the move and the final roll."""
        c.delete("all")
        c.create_text(60, 12, text=f.name.upper(), fill="#a6adc8", font=("Arial", 9, "bold"))
        last = self.battle.last_roll.get(f)
        if last is None:
            c.create_text(60, 80, text="?", fill="#585b70", font=(self.symbol_font, 54))
        elif last.get("broken"):
            c.create_text(60, 80, text="BROKEN", fill="#f1c40f", font=("Arial", 14, "bold"))
            c.create_text(60, 110, text="skips turn", fill="#a6adc8", font=("Arial", 9))
        else:
            c.create_text(60, 62, text=Dice.face(last["die"]), fill="white", font=(self.symbol_font, 56))
            c.create_text(60, 120, text=f"Roll {last['total']}", fill="#f9e2af", font=("Arial", 15, "bold"))
            c.create_text(60, 148, text=last["action"], fill="#cdd6f4", font=("Arial", 9), width=110)

    @staticmethod
    def bar(c, x, y, value, maximum, color, label, text_color="white"):
        w = 345
        c.create_rectangle(x, y, x + w, y + 24, outline="white", fill="#2a2a3c")
        if value > 0:
            c.create_rectangle(x, y, x + w * value / maximum, y + 24, fill=color, width=0)
        c.create_text(x + w / 2, y + 12, text=label, fill=text_color if value / maximum > 0.45 else "white",
                      font=("Arial", 10, "bold"))

    def write_log(self, lines, clear=False):
        self.log.config(state="normal")
        if clear:
            self.log.delete("1.0", "end")
        for line in lines:
            tag = ""
            if line.startswith("──"):
                tag = "header"
            elif line.startswith("▸"):
                tag = "outcome"
            elif line.startswith("★"):
                tag = "alert"
            elif line.startswith("   "):
                tag = "effect"
            elif line.endswith("play again."):
                tag = "final"
            self.log.insert("end", line + "\n", tag)
        self.log.see("end")
        self.log.config(state="disabled")

    # ---------- how-to-play window ----------
    def show_guide(self):
        win = tk.Toplevel(self.root)
        win.title("How to Play - Dicebreak")
        win.configure(bg=BG)
        text = tk.Text(win, width=80, height=34, wrap="word", bg="#11111b", fg="#cdd6f4",
                       font=(self.symbol_font, 10), padx=10, pady=8)
        scroll = tk.Scrollbar(win, command=text.yview)
        text.config(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        text.pack(side="left", fill="both", expand=True)
        text.tag_configure("heading", foreground="#89b4fa", font=(self.symbol_font, 11, "bold"),
                           spacing1=8)
        for line in GUIDE.splitlines():
            if line.startswith("# "):
                text.insert("end", line[2:] + "\n", "heading")
            else:
                text.insert("end", line + "\n")
        text.config(state="disabled")
