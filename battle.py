"""Battle logic: resolves one simultaneous round (no GUI code here)."""
from actions import Attack, Defense, build_actions
from dice import Dice


class Side:
    """Bundles a fighter with what they did this round."""

    def __init__(self, fighter):
        self.fighter = fighter
        self.name = fighter.name
        self.action = None   # None means Broken (skipped turn)
        self.die = 0
        self.roll = 0
        self.was_broken = fighter.is_broken()
        self.extras = []     # extra effect text, e.g. "+2 next roll"
        self.before = None

    def snapshot(self):
        f = self.fighter
        self.before = (f.get_hp(), f.get_poise(), f.get_sp())

    def effects(self):
        """Short text of what changed for this fighter, e.g. '-8 HP, -3 Poise'."""
        f = self.fighter
        hp, poise, sp = self.before
        parts = []
        for label, now, then in (("HP", f.get_hp(), hp), ("Poise", f.get_poise(), poise),
                                 ("SP", f.get_sp(), sp)):
            if now != then:
                parts.append(f"{now - then:+d} {label}")
        return ", ".join(parts + self.extras)


class Battle:
    TYPE_BONUS = 2
    BROKEN_MULTIPLIER = 1.5
    DEFENSE_CLASH_POISE = 3

    def __init__(self, player, enemy, dice=None):
        self.player = player
        self.enemy = enemy
        self.dice = dice or Dice(6)
        self.actions = build_actions()
        self.round = 0
        # what each fighter last rolled, shown on the big dice cards in the UI
        self.last_roll = {player: None, enemy: None}

    def available_actions(self, fighter):
        return [a for a in self.actions if fighter.can_afford(a)]

    def is_over(self):
        return not (self.player.is_alive() and self.enemy.is_alive())

    def winner_text(self):
        if not self.is_over():
            return ""
        if self.player.is_alive():
            return "You win!"
        if self.enemy.is_alive():
            return "You lose!"
        return "Draw!"

    # ---------------------------------------------------------- helpers
    def _type_bonus(self, side, other):
        """+2 when both fight with attacks and this side's type has advantage."""
        if side.action is None or other.action is None:
            return 0
        if isinstance(side.action, Attack) and side.action.beats(other.action):
            return self.TYPE_BONUS
        return 0

    def _roll_dice(self, side, type_bonus):
        """Roll the die and return the log text, e.g. '⚃ 4 +1 mod +2 type = 7'."""
        act = side.action
        side.die = self.dice.roll()
        evade = side.fighter.consume_roll_bonus()
        mod = act.roll_mod if isinstance(act, Attack) else 0
        side.roll = side.die + mod + type_bonus + evade
        self.last_roll[side.fighter] = {"die": side.die, "total": side.roll, "action": act.name}
        text = f"{Dice.face(side.die)} {side.die}"
        for value, label in ((mod, "mod"), (type_bonus, "type"), (evade, "evade")):
            if value:
                text += f" {value:+d} {label}"
        if mod or type_bonus or evade:
            text += f" = {side.roll}"
        return text

    # ------------------------------------------------------ resolutions
    def _attack_clash(self, a, b, log):
        if a.roll == b.roll:
            log.append("▸ Clash tied - no damage.")
            return None
        win, lose = (a, b) if a.roll > b.roll else (b, a)
        verb = "win" if win.name == "You" else "wins"
        log.append(f"▸ {win.name} {verb} the clash!")
        lose.fighter.take_damage(win.action.hp_damage(win.roll))
        lose.fighter.lose_poise(win.action.poise_damage(win.roll - lose.roll))
        win.extras.append("+1 SP")
        return win

    def _attack_vs_defense(self, att, dfn, log):
        res = dfn.action.respond(att.action, att.roll, dfn.roll)
        log.append(f"▸ {res.note}")
        dfn.fighter.restore_poise(res.defender_poise_gain)
        dfn.fighter.take_damage(res.hp_damage)
        dfn.fighter.lose_poise(res.defender_poise_loss)
        att.fighter.lose_poise(res.attacker_poise_loss)
        if res.next_roll_bonus:
            dfn.fighter.set_roll_bonus(res.next_roll_bonus)
            dfn.extras.append(f"+{res.next_roll_bonus} next roll")
        if att.action.sp_drain():
            dfn.fighter.drain_sp(att.action.sp_drain())

    def _free_hit(self, att, target, log):
        dmg = int(att.action.hp_damage(att.roll) * self.BROKEN_MULTIPLIER)
        log.append(f"▸ {target.name} is Broken - 1.5x damage!")
        target.fighter.take_damage(dmg)

    # -------------------------------------------------------- main round
    def play_round(self):
        self.round += 1
        p, e = Side(self.player), Side(self.enemy)
        log = [f"── Round {self.round} ──"]

        for side, foe in ((p, self.enemy), (e, self.player)):
            if not side.was_broken:
                side.action = side.fighter.choose_action(self.available_actions(side.fighter), foe)
                side.fighter.spend_sp(side.action.sp_cost)
            side.snapshot()

        for side, other in ((p, e), (e, p)):
            if side.action is None:
                self.last_roll[side.fighter] = {"broken": True}
                log.append(f"{side.name}: BROKEN - skips turn")
            else:
                text = self._roll_dice(side, self._type_bonus(side, other))
                log.append(f"{side.name}: {side.action} {text}")

        clash_winner = None
        pa, ea = p.action, e.action
        if pa is None and ea is None:
            pass
        elif pa is None or ea is None:
            actor, target = (e, p) if pa is None else (p, e)
            if isinstance(actor.action, Attack):
                self._free_hit(actor, target, log)
            else:
                log.append("▸ Nothing to defend against.")
        elif isinstance(pa, Attack) and isinstance(ea, Attack):
            clash_winner = self._attack_clash(p, e, log)
        elif isinstance(pa, Defense) and isinstance(ea, Defense):
            log.append(f"▸ Both defend: +{self.DEFENSE_CLASH_POISE} Poise each.")
            for s in (p, e):
                s.fighter.restore_poise(self.DEFENSE_CLASH_POISE)
        else:
            att, dfn = (p, e) if isinstance(pa, Attack) else (e, p)
            self._attack_vs_defense(att, dfn, log)

        # what changed (before the routine +1 SP regen)
        changes = [f"   {s.name}: {s.effects()}" for s in (p, e) if s.effects()]
        log.extend(changes or ["   No damage."])

        # end of round: SP regen, clash bonus, break handling
        for s in (p, e):
            s.fighter.gain_sp(1)
        if clash_winner:
            clash_winner.fighter.gain_sp(1)
        for s in (p, e):
            if s.was_broken:
                s.fighter.recover_from_break()
                log.append(f"• {s.name} recovers - Poise refilled.")
            elif s.fighter.is_broken():
                log.append(f"★ {s.name} {'are' if s.name == 'You' else 'is'} poise BROKEN! Stunned for 1 turn! Takes 1.5x damage.")
        return log
