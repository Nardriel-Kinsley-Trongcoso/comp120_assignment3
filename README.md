# Dicebreak

**Group 3** - Software Engineering Fundamentals (SEC. 003)
**Submitted by:** Nardriel Kinsley Trongcoso, Yalda Yaqubi
**Submitted to:** Professor Ayesha Manzer
**GitHub repository:** https://github.com/Nardriel-Kinsley-Trongcoso/comp120_assignment3
## Description and objective
Dicebreak is a 1v1 turn-based dice duel against the computer. Both fighters secretly pick an action at the same time, roll a die (shown as ⚀ to ⚅) and compare results. Reduce your opponent's **HP** to 0 to win, and **Break** their Poise to land free 1.5x hits.

## How to run
Requires Python 3.8+ (Tkinter ships with the standard Python installer).
```
git clone https://github.com/Nardriel-Kinsley-Trongcoso/comp120_assignment3
cd comp120_assignment3
python main.py
```
Run the tests with `python -m unittest -v`.

## Controls
Pick an opponent with the **New game vs** buttons (👺 Goblin, ♞ Knight, 🐉 Dragon), then click an action button (each shows its SP cost and effect). **? How to Play** opens the in-game guide. If you are Broken, click **Broken: skip turn**. The big dice cards on either side of the battle log show each fighter's last die and final roll.

## Game rules
| Stat | Rule |
|------|------|
| HP | At 0 you lose. |
| Poise | At 0 DICEBREAK occurs and you get stunned for 1 turn. |
| SP (special skill points) | Spent on special attacks and defenses. +1 per turn, +1 extra for winning an attack clash. Everyone starts with a full pool. |
| Dice | Each fighter rolls 1d6 per turn. Roll = die + action bonus (mod) + type advantage (type) + Evade bonus. |
| Type advantage | +2 to the roll in an attack clash. |
| DICEBREAK | Stunned for 1 turn, take 1.5x HP damage, then Poise refills to full. |

| Fighter | HP | Poise | SP | Notes |
|---------|----|-------|----|-------|
| You ⚔️ | 50 | 15 | 10 | |
| Goblin 👺 (easy) | 35 | 10 | 7 | Rarely defends |
| Knight ♞ (medium) | 50 | 15 | 10 | Same stats as the player |
| Dragon 🐉 (hard) | 100 | 12 | 8 | |

**Type triangle:** Slash beats Pierce, Pierce beats Blunt, Blunt beats Slash. Every variant counts as its parent type.

| Type | Version | SP | Effect |
|------|---------|----|--------|
| Slash | Slash | 0 | Normal roll and damage |
| Slash | Quick Slash | 1 | Roll +1, Poise damage -2 |
| Slash | Heavy Slash | 1 | Roll -1, Poise damage +2 |
| Pierce | Pierce | 0 | Normal roll and damage |
| Pierce | Thrust | 1 | Halves Guard's roll, Poise damage -1 |
| Pierce | Feint | 1 | HP damage -2, drains 1 SP from a defender |
| Blunt | Blunt | 0 | Normal roll and damage |
| Blunt | Smash | 1 | Poise damage +3, HP damage -2 |
| Blunt | Crush | 1 | HP damage +2, Poise damage -2 |

| Defense | SP | Effect |
|---------|----|--------|
| Guard | 6 | Blocks HP damage equal to your roll and restores Poise equal to half your roll. If your roll beats the attacker's, they lose Poise equal to the margin + 1. |
| Evade | 3 | If your roll beats the attack: no damage and +2 on your next roll. Otherwise you take full HP damage and lose Poise equal to half the attack roll. |

**Clashes:** Attack vs Attack - higher roll wins; the loser loses HP equal to the winner's roll and Poise equal to the margin (a tie does nothing). Attack vs Guard/Evade - see the table above. Defense vs Defense - nothing happens, each recovers 3 Poise. You cannot pick an action you cannot afford.

**Reading the battle log:** `Heavy Slash ⚃ 4 -1 mod +2 type = 5` means the die showed 4, the move's modifier was -1, type advantage gave +2, so the roll is 5.

## Main classes
| Class | File | Responsibility |
|-------|------|----------------|
| `Action` (abstract) | actions.py | Base for everything a fighter can pick |
| `Attack` (abstract), `SlashAttack`, `PierceAttack`, `BluntAttack` | actions.py | Attack types and the type triangle |
| `QuickSlash`, `HeavySlash`, `Thrust`, `Feint`, `Smash`, `Crush` | actions.py | Attack variants |
| `Defense` (abstract), `Guard`, `Evade` | actions.py | Defenses and how they resolve an attack |
| `Fighter` (abstract), `Player`, `Enemy` -> `Goblin`, `Knight`, `Dragon` | fighters.py | HP/Poise/SP state, choosing an action, difficulty stats, colour palette |
| `Battle` | battle.py | Resolves a round and builds the battle log |
| `Dice` | dice.py | Rolls the d6 and gives the ⚀-⚅ symbols |
| `GameApp` | game_ui.py | Tkinter interface and in-game guide |

## OOP principles
- **Encapsulation:** `Fighter` keeps `__hp`, `__poise`, `__sp`, `__broken` and `__roll_bonus` private; they change only through methods such as `take_damage()`, `lose_poise()`, `spend_sp()`.
- **Inheritance:** variants inherit from their type class (`QuickSlash` -> `SlashAttack` -> `Attack` -> `Action`); `Player` and `Enemy` inherit from `Fighter`; `Goblin`, `Knight` and `Dragon` inherit from `Enemy` and only change stats and behaviour settings.
- **Polymorphism:** `Guard.respond()` and `Evade.respond()` resolve an attack differently; `Thrust` and `Feint` override `modify_guard_roll()` and `sp_drain()`; `Player.choose_action()` (button click) differs from `Enemy.choose_action()` (AI), and each enemy difficulty tunes it with its own `DEFENSE_WEIGHT`.
- **Abstraction:** `Action`, `Attack`, `Defense` and `Fighter` are `ABC` classes with `@abstractmethod`s that the concrete classes implement.

## Libraries
Python standard library only: `tkinter`, `abc`, `random`, `unittest`.

## Group contributions
| Member | Contribution |
|--------|--------------|
| Nardriel Kinsley Trongcoso | Coming up with concepts, Making Brainstorm Board, Constructing the project, Testing the Project, Polishing |
| Yalda Yaqubi | Discussing Ideas, Recommending Changes, Pointing out Design Flaws, Keeping up with Communication, Ensuring the project is submitted on time |
