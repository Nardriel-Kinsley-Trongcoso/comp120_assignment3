"""All actions a fighter can choose.

Abstraction : Action, Attack and Defense are abstract classes.
Inheritance : SlashAttack -> QuickSlash, HeavySlash, etc.
Polymorphism: every Defense implements respond() differently; Thrust and Feint
              override hooks (modify_guard_roll / sp_drain) that Battle calls
              on any Attack without knowing which one it is.
"""
from abc import ABC, abstractmethod


class Action(ABC):
    def __init__(self, name, sp_cost, short):
        self.name = name
        self.sp_cost = sp_cost
        self.short = short  # one-line effect text shown on the button

    @abstractmethod
    def describe(self):
        """Longer text used in the log / README."""

    def __str__(self):
        return self.name


# ------------------------------------------------------------------ attacks
class Attack(Action):
    def __init__(self, name, short, sp_cost=0, roll_mod=0, hp_mod=0, poise_mod=0):
        super().__init__(name, sp_cost, short)
        self.roll_mod = roll_mod      # added to the dice roll
        self.hp_mod = hp_mod          # added to HP damage
        self.poise_mod = poise_mod    # added to Poise damage

    @abstractmethod
    def attack_type(self):
        """'Slash', 'Pierce' or 'Blunt'."""

    @abstractmethod
    def beats_type(self):
        """The attack type this one has advantage over."""

    def beats(self, other):
        return isinstance(other, Attack) and self.beats_type() == other.attack_type()

    def hp_damage(self, roll):
        return max(0, roll + self.hp_mod)

    def poise_damage(self, base):
        return max(0, base + self.poise_mod)

    # hooks that special variants override
    def modify_guard_roll(self, guard_roll):
        return guard_roll

    def sp_drain(self):
        return 0

    def describe(self):
        return f"{self.name} ({self.attack_type()}): {self.short}"


class SlashAttack(Attack):
    def __init__(self, name="Slash", short="Normal roll and damage", **mods):
        super().__init__(name, short, **mods)

    def attack_type(self):
        return "Slash"

    def beats_type(self):
        return "Pierce"


class PierceAttack(Attack):
    def __init__(self, name="Pierce", short="Normal roll and damage", **mods):
        super().__init__(name, short, **mods)

    def attack_type(self):
        return "Pierce"

    def beats_type(self):
        return "Blunt"


class BluntAttack(Attack):
    def __init__(self, name="Blunt", short="Normal roll and damage", **mods):
        super().__init__(name, short, **mods)

    def attack_type(self):
        return "Blunt"

    def beats_type(self):
        return "Slash"


class QuickSlash(SlashAttack):
    def __init__(self):
        super().__init__("Quick Slash", "Roll +1, Poise dmg -2", sp_cost=1, roll_mod=1, poise_mod=-2)


class HeavySlash(SlashAttack):
    def __init__(self):
        super().__init__("Heavy Slash", "Roll -1, Poise dmg +2", sp_cost=1, roll_mod=-1, poise_mod=2)


class Thrust(PierceAttack):
    def __init__(self):
        super().__init__("Thrust", "Halves Guard's roll, Poise dmg -1", sp_cost=1, poise_mod=-1)

    def modify_guard_roll(self, guard_roll):
        return guard_roll // 2


class Feint(PierceAttack):
    def __init__(self):
        super().__init__("Feint", "HP dmg -2, drains 1 SP from a defender", sp_cost=1, hp_mod=-2)

    def sp_drain(self):
        return 1


class Smash(BluntAttack):
    def __init__(self):
        super().__init__("Smash", "Poise dmg +3, HP dmg -2", sp_cost=1, hp_mod=-2, poise_mod=3)


class Crush(BluntAttack):
    def __init__(self):
        super().__init__("Crush", "HP dmg +2, Poise dmg -2", sp_cost=1, hp_mod=2, poise_mod=-2)


# ----------------------------------------------------------------- defenses
class DefenseResult:
    """Everything a defense decides about one clash with an attack."""

    def __init__(self):
        self.hp_damage = 0
        self.defender_poise_loss = 0
        self.defender_poise_gain = 0
        self.attacker_poise_loss = 0
        self.next_roll_bonus = 0
        self.note = ""


class Defense(Action):
    def describe(self):
        return f"{self.name} ({self.sp_cost} SP): {self.short}"

    @abstractmethod
    def respond(self, attack, attack_roll, defense_roll):
        """Return a DefenseResult for this defense against `attack`."""


class Guard(Defense):
    def __init__(self):
        super().__init__("Guard", 6, "Block dmg = roll, regain Poise = half roll")

    def respond(self, attack, attack_roll, defense_roll):
        guard_roll = attack.modify_guard_roll(defense_roll)  # Thrust halves it
        res = DefenseResult()
        res.hp_damage = max(0, attack.hp_damage(attack_roll) - guard_roll)
        res.defender_poise_gain = defense_roll // 2
        if guard_roll > attack_roll:
            res.attacker_poise_loss = guard_roll - attack_roll + 1
            res.note = "Guard overpowers the attack!"
        elif attack_roll > guard_roll:
            res.defender_poise_loss = attack.poise_damage(attack_roll - guard_roll)
            res.note = "Guard is pushed back."
        else:
            res.note = "Guard holds."
        return res


class Evade(Defense):
    def __init__(self):
        super().__init__("Evade", 3, "Beat the roll: no dmg, +2 next roll")

    def respond(self, attack, attack_roll, defense_roll):
        res = DefenseResult()
        if defense_roll > attack_roll:
            res.next_roll_bonus = 2
            res.note = "Evade succeeds!"
        else:
            res.hp_damage = attack.hp_damage(attack_roll)
            res.defender_poise_loss = attack.poise_damage(attack_roll // 2)
            res.note = "Evade fails!"
        return res


def build_actions():
    """All 11 actions in button order (3 per attack type, then defenses)."""
    return [SlashAttack(), QuickSlash(), HeavySlash(),
            PierceAttack(), Thrust(), Feint(),
            BluntAttack(), Smash(), Crush(),
            Guard(), Evade()]
