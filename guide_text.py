"""Text for the in-game How to Play window.
Lines starting with '# ' are headings; everything else is body text."""

GUIDE = """\
# GOAL
Reduce your opponent's HP to 0. Break their Poise to land free 1.5x hits.

# CHOOSE AN OPPONENT
Goblin (easy): 35 HP, 10 Poise, 7 SP. Reckless, rarely defends.
Knight (medium): 50 HP, 15 Poise, 10 SP. Same stats as you.
Dragon (hard): 100 HP, 12 Poise, 8 SP.
You always have 50 HP, 15 Poise and 10 SP.

# EACH TURN
1. You and the enemy each pick one action in secret.
2. Both roll a die (⚀ to ⚅). Your roll = die + action bonus (mod) + type advantage (type).
3. Rolls are compared (see below). Then both fighters regain +1 SP.
The battle log shows each roll as, for example:  Heavy Slash ⚃ 4 -1 mod +2 type = 5

# YOUR BARS
HP: your health. At 0 you lose.
Poise: your balance. At 0 DICEBREAK occurs and you are stunned for 1 turn.
SP (special skill points): spent on special attacks and defenses. You gain +1 SP each turn, +1 extra for winning an attack clash.

# THE TYPE TRIANGLE
Slash beats Pierce, Pierce beats Blunt, Blunt beats Slash.
In an attack clash, the winning type gets +2 to its roll. Every variant counts as its parent type.

# ATTACK vs ATTACK
Higher roll wins. The loser loses HP equal to the winner's roll and Poise equal to the margin. A tie does nothing.

# ATTACKS
Standard attacks (Slash, Pierce, Blunt) are free. Each type also has two variants that cost 1 SP:
Slash: Quick (roll +1, Poise dmg -2) | Heavy (roll -1, Poise dmg +2)
Pierce: Thrust (halves Guard's roll, Poise dmg -1) | Feint (HP dmg -2, drains 1 SP from a defender)
Blunt: Smash (Poise dmg +3, HP dmg -2) | Crush (HP dmg +2, Poise dmg -2)

# DEFENSES (work against any attack type)
Guard (6 SP): blocks HP damage equal to your roll and restores Poise equal to half your roll. If your roll beats the attack, the attacker loses Poise equal to the margin + 1.
Evade (3 SP): if your roll beats the attack, you take nothing and get +2 on your next roll. If not, you take full damage and lose Poise equal to half the attack roll.
Defense vs Defense: nothing happens, both recover 3 Poise.
You cannot pick an action you cannot afford.

# DICEBREAK
At 0 Poise you get stunned for 1 turn and take 1.5x HP damage. Then your Poise refills.

# TIPS
- Standard attacks never cost SP, so you can always fight.
- Watch the enemy's SP: under 3 they cannot Evade, under 6 they cannot Guard.
- Heavy Slash and Smash chip away Poise to cause a Break; Crush is for finishing.
- Evade is risky against high rolls, but the +2 bonus sets up your next attack.
"""
