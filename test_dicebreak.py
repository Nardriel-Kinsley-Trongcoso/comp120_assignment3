"""Unit tests for the game rules (run with: python -m unittest -v)."""
import random
import unittest

from actions import (SlashAttack, QuickSlash, HeavySlash, PierceAttack, Thrust, Feint,
                     BluntAttack, Smash, Crush, Guard, Evade, Action, Attack, Defense,
                     build_actions)
from battle import Battle
from dice import Dice
from fighters import Player, Enemy, Fighter, Goblin, Knight, Dragon, ENEMIES


class FixedDice(Dice):
    """Dice that return a scripted list of rolls."""

    def __init__(self, values):
        super().__init__()
        self.values = list(values)

    def roll(self):
        return self.values.pop(0)


def play(player_action, enemy_action, rolls, enemy_cls=Knight):
    battle = Battle(Player(), enemy_cls(), FixedDice(rolls))
    battle.player.set_choice(player_action)
    battle.enemy.choose_action = lambda available, opponent: enemy_action
    return battle, battle.play_round()


class TestStats(unittest.TestCase):
    def test_player_stats(self):
        f = Player()
        self.assertEqual((f.get_hp(), f.get_poise(), f.get_sp()), (50, 15, 10))

    def test_difficulties(self):
        stats = {n: (c().get_hp(), c().get_poise(), c().get_sp()) for n, c in ENEMIES.items()}
        self.assertEqual(stats, {"Goblin": (30, 10, 7), "Knight": (50, 15, 10),
                                 "Dragon": (100, 15, 8)})

    def test_private_attributes(self):
        f = Player()
        self.assertFalse(hasattr(f, "hp"))
        with self.assertRaises(AttributeError):
            f.__hp

    def test_sp_cap_and_spend(self):
        f = Goblin()
        f.gain_sp(10)
        self.assertEqual(f.get_sp(), 7)
        with self.assertRaises(ValueError):
            f.spend_sp(8)

    def test_abstract_classes(self):
        for cls in (Action, Attack, Defense, Fighter):
            with self.assertRaises(TypeError):
                cls()

    def test_sp_costs(self):
        costs = {a.name: a.sp_cost for a in build_actions()}
        for normal in ("Slash", "Pierce", "Blunt"):
            self.assertEqual(costs[normal], 0)
        for special in ("Quick Slash", "Heavy Slash", "Thrust", "Feint", "Smash", "Crush"):
            self.assertEqual(costs[special], 1)
        self.assertEqual((costs["Guard"], costs["Evade"]), (6, 3))


class TestClashes(unittest.TestCase):
    def test_type_advantage_is_in_the_roll_line(self):
        # Slash 3 +2 type = 5 beats Pierce 4
        battle, log = play(SlashAttack(), PierceAttack(), [3, 4])
        self.assertTrue(any("+2 type = 5" in line for line in log if line.startswith("You:")))
        self.assertFalse(any("type" in line for line in log if line.startswith("Knight:")))
        self.assertEqual(battle.enemy.get_hp(), 50 - 5)
        self.assertEqual(battle.enemy.get_poise(), 15 - 1)

    def test_mod_and_type_shown_together(self):
        # Heavy Slash 4 -1 mod +2 type = 5
        _, log = play(HeavySlash(), PierceAttack(), [4, 1])
        self.assertIn("You: Heavy Slash ⚃ 4 -1 mod +2 type = 5", log)

    def test_clash_bonus_sp(self):
        battle = Battle(Player(), Knight(), FixedDice([6, 1]))
        battle.player.spend_sp(5)
        battle.player.set_choice(SlashAttack())
        battle.enemy.choose_action = lambda a, o: SlashAttack()
        battle.play_round()
        self.assertEqual(battle.player.get_sp(), 5 + 1 + 1)  # regen + clash win

    def test_tie_does_nothing(self):
        battle, _ = play(SlashAttack(), SlashAttack(), [4, 4])
        self.assertEqual((battle.player.get_hp(), battle.enemy.get_hp()), (50, 50))

    def test_thrust_poise_penalty(self):
        # Thrust 6 +2 type = 8 vs Blunt 1: margin 7, poise dmg 7 - 1 = 6
        battle, _ = play(Thrust(), BluntAttack(), [6, 1])
        self.assertEqual(battle.enemy.get_poise(), 15 - 6)
        self.assertEqual(battle.enemy.get_hp(), 50 - 8)


class TestDefenses(unittest.TestCase):
    def test_guard_blocks(self):
        battle, _ = play(SlashAttack(), Guard(), [5, 4])
        self.assertEqual(battle.enemy.get_hp(), 50 - 1)       # 5 - 4 blocked
        self.assertEqual(battle.enemy.get_sp(), 10 - 6 + 1)   # paid 6, regen 1

    def test_guard_overpowers(self):
        battle, _ = play(SlashAttack(), Guard(), [2, 5])
        self.assertEqual(battle.enemy.get_hp(), 50)
        self.assertEqual(battle.player.get_poise(), 15 - (5 - 2 + 1))

    def test_thrust_halves_guard(self):
        battle, _ = play(Thrust(), Guard(), [6, 6])           # guard 6 -> 3
        self.assertEqual(battle.enemy.get_hp(), 50 - 3)

    def test_evade_success_and_bonus(self):
        battle, _ = play(Crush(), Evade(), [3, 6])
        self.assertEqual(battle.enemy.get_hp(), 50)
        self.assertEqual(battle.enemy.get_roll_bonus(), 2)
        self.assertEqual(battle.enemy.get_sp(), 10 - 3 + 1)

    def test_evade_failure(self):
        battle, _ = play(SlashAttack(), Evade(), [5, 2])
        self.assertEqual(battle.enemy.get_hp(), 50 - 5)
        self.assertEqual(battle.enemy.get_poise(), 15 - 2)

    def test_feint_drains_sp(self):
        battle, _ = play(Feint(), Guard(), [3, 3])
        self.assertEqual(battle.enemy.get_sp(), 10 - 6 - 1 + 1)

    def test_defense_vs_defense(self):
        battle, _ = play(Guard(), Evade(), [3, 3])
        self.assertEqual((battle.player.get_hp(), battle.enemy.get_hp()), (50, 50))

    def test_cannot_afford(self):
        battle = Battle(Player(), Knight())
        battle.player.spend_sp(10)
        names = [a.name for a in battle.available_actions(battle.player)]
        self.assertEqual(sorted(names), ["Blunt", "Pierce", "Slash"])


class TestBreak(unittest.TestCase):
    def test_break_flow(self):
        battle = Battle(Player(), Knight(), FixedDice([6, 1, 6]))
        battle.enemy.lose_poise(14)                       # poise 1
        battle.player.set_choice(SlashAttack())
        battle.enemy.choose_action = lambda a, o: BluntAttack()
        battle.play_round()                               # Slash 6 vs Blunt 1+2 -> dmg 6
        self.assertTrue(battle.enemy.is_broken())
        battle.player.set_choice(SlashAttack())
        battle.play_round()                               # enemy skips, takes 1.5 x 6 = 9
        self.assertEqual(battle.enemy.get_hp(), 50 - 6 - 9)
        self.assertFalse(battle.enemy.is_broken())
        self.assertEqual(battle.enemy.get_poise(), 15)


class TestWholeGames(unittest.TestCase):
    def test_random_games_finish_and_stay_in_range(self):
        for enemy_cls in ENEMIES.values():
            for seed in range(300):
                random.seed(seed)
                battle = Battle(Player(), enemy_cls())
                for _ in range(600):
                    if battle.is_over():
                        break
                    battle.player.set_choice(random.choice(battle.available_actions(battle.player)))
                    battle.play_round()
                    for f in (battle.player, battle.enemy):
                        self.assertTrue(0 <= f.get_hp() <= f.MAX_HP)
                        self.assertTrue(0 <= f.get_poise() <= f.MAX_POISE)
                        self.assertTrue(0 <= f.get_sp() <= f.MAX_SP)
                self.assertTrue(battle.is_over())


if __name__ == "__main__":
    unittest.main()
