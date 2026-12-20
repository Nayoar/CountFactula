import numpy as np

from basic_regret.games import Game


class RockPaperScissors(Game):

  def __init__(self):
    self.actions = np.array([0, 1, 2])
    self.default_strategy = np.array([1/3, 1/3, 1/3])

  @classmethod
  def get_outcome(cls, me: int, opp: int) -> int:
    return (me - opp + 1) % 3 - 1