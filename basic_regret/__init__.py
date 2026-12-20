import numpy as np

from basic_regret.games import Game


class BasicRegret:


  def __init__(self, game: Game):
    self.game = game
    self.actions = np.array(self.game.actions)
    n = np.size(self.actions, axis=0)
    self.regret_sum = np.zeros(n)
    self.strategy = game.default_strategy
    self.strategy_sum = np.zeros(n)


  def train_step(self, opp) -> None:

    me = self.game.play(self.strategy)
    self.regret_sum += self.game.get_regrets(me, opp)
    new_strategy = np.clip(self.regret_sum, min=0)

    normalising_sum = new_strategy.sum()
    if normalising_sum <= 0:
      self.strategy = self.game.default_strategy
    else:
      self.strategy = new_strategy / normalising_sum

    self.strategy_sum += self.strategy


  def train(self, T: int, opp_strategy=None):

    for i in range(T):
      if opp_strategy is None:
        opp = self.game.play(self.strategy)
      else:
        opp = self.game.play(opp_strategy)
      self.train_step(opp)

    normalising_sum = self.strategy_sum.sum()
    if normalising_sum <= 0:
      return self.game.default_strategy
    else:
      return self.strategy_sum / normalising_sum