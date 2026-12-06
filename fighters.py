"""Fighters: abstract Fighter with Player and three Enemy difficulties."""
import random
from abc import ABC, abstractmethod
from actions import Attack

# Colour palettes (HP bar, Poise bar, SP pips). The enemy's Poise (yellow) and
# SP (blue) are deliberately different shades from the player's.
PLAYER_PALETTE = {"hp": "#2ecc71", "poise": "#f4d03f", "sp": "#85c1e9"}
ENEMY_PALETTE = {"hp": "#e74c3c", "poise": "#9a7d0a", "sp": "#1f618d"}


class Fighter(ABC):
    """Encapsulation: HP, Poise, SP, broken state and roll bonus are private
    and can only be changed through the methods below. Subclasses set the
    class-level stats (MAX_HP, MAX_POISE, MAX_SP) and a display SYMBOL."""

    MAX_HP = 50
    MAX_POISE = 15
    MAX_SP = 10
    SYMBOL = ""

    def __init__(self, name, palette=None):
        self.name = name
        self.palette = palette or PLAYER_PALETTE
        self.__hp = self.MAX_HP
        self.__poise = self.MAX_POISE
        self.__sp = self.MAX_SP          # fighters start with a full SP pool
        self.__broken = False
        self.__roll_bonus = 0

    # ---- read access ----
    def get_hp(self):
        return self.__hp

    def get_poise(self):
        return self.__poise

    def get_sp(self):
        return self.__sp

    def get_roll_bonus(self):
        return self.__roll_bonus

    def is_broken(self):
        return self.__broken

    def is_alive(self):
        return self.__hp > 0

    def can_afford(self, action):
        return self.__sp >= action.sp_cost

    # ---- controlled changes ----
    def take_damage(self, amount):
        self.__hp = max(0, self.__hp - amount)

    def lose_poise(self, amount):
        self.__poise = max(0, self.__poise - amount)
        if self.__poise == 0:
            self.__broken = True

    def restore_poise(self, amount):
        if not self.__broken:
            self.__poise = min(self.MAX_POISE, self.__poise + amount)

    def recover_from_break(self):
        self.__poise = self.MAX_POISE
        self.__broken = False

    def spend_sp(self, amount):
        if amount > self.__sp:
            raise ValueError("Not enough SP")
        self.__sp -= amount

    def drain_sp(self, amount):
        self.__sp = max(0, self.__sp - amount)

    def gain_sp(self, amount):
        self.__sp = min(self.MAX_SP, self.__sp + amount)

    def set_roll_bonus(self, amount):
        self.__roll_bonus = amount

    def consume_roll_bonus(self):
        bonus, self.__roll_bonus = self.__roll_bonus, 0
        return bonus

    @abstractmethod
    def choose_action(self, available_actions, opponent):
        """Return the Action chosen this turn (polymorphic)."""


class Player(Fighter):
    """Human: the action comes from the button the user clicked."""

    SYMBOL = "⚔️"

    def __init__(self, name="You"):
        super().__init__(name, PLAYER_PALETTE)
        self._clicked = None

    def set_choice(self, action):
        self._clicked = action

    def choose_action(self, available_actions, opponent):
        action, self._clicked = self._clicked, None
        return action


class Enemy(Fighter):
    """Computer opponent: weighted random choice among affordable actions.
    Difficulty is set by the subclass (stats and how often it defends)."""

    DEFENSE_WEIGHT = 2   # attacks have weight 1; higher = defends more often

    def __init__(self, name="Enemy"):
        super().__init__(name, ENEMY_PALETTE)

    def choose_action(self, available_actions, opponent):
        if opponent.is_broken():  # free hit, no reason to defend
            attacks = [a for a in available_actions if isinstance(a, Attack)]
            return random.choice(attacks)
        weights = [1 if isinstance(a, Attack) else self.DEFENSE_WEIGHT for a in available_actions]
        return random.choices(available_actions, weights=weights, k=1)[0]


class Goblin(Enemy):
    """Easy: low stats and reckless (rarely defends)."""
    MAX_HP, MAX_POISE, MAX_SP = 30, 10, 7
    SYMBOL = "👺"
    DEFENSE_WEIGHT = 1

    def __init__(self):
        super().__init__("Goblin")


class Knight(Enemy):
    """Medium: same stats as the player."""
    MAX_HP, MAX_POISE, MAX_SP = 50, 15, 10
    SYMBOL = "♞"

    def __init__(self):
        super().__init__("Knight")


class Dragon(Enemy):
    """Hard: huge HP pool."""
    MAX_HP, MAX_POISE, MAX_SP = 100, 15, 8
    SYMBOL = "🐉"

    def __init__(self):
        super().__init__("Dragon")


# Difficulty choices in menu order
ENEMIES = {"Goblin": Goblin, "Knight": Knight, "Dragon": Dragon}
