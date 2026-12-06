"""A tiny Dice class so the rest of the game never calls random directly."""
import random

FACES = "⚀⚁⚂⚃⚄⚅"  # die faces 1-6


class Dice:
    def __init__(self, sides=6):
        self.sides = sides

    def roll(self):
        return random.randint(1, self.sides)

    @staticmethod
    def face(value):
        """Unicode die symbol for a roll of 1-6."""
        return FACES[value - 1]
