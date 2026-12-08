import numpy as np


class Game:

  actions: np.ndarray
  default_strategy: np.ndarray

  @classmethod
  def get_outcome(cls, me, opp): pass

  @classmethod
  def get_regrets(cls, me, opp): pass
  
  @classmethod
  def play(cls, strategy): pass


class RockPaperScissors(Game):

  actions = np.array([0, 1, 2])
  default_strategy = np.array([1/3, 1/3, 1/3])

  @classmethod
  def get_outcome(cls, me: int, opp: int) -> int:
    return (me - opp + 1) % 3 - 1

  @classmethod
  def get_regrets(cls, me: int, opp: int) -> np.ndarray[int]:
    return np.array([
      cls.get_outcome(a, opp) - cls.get_outcome(me, opp) for a in cls.actions
    ])

  @classmethod
  def play(cls, strategy) -> int:
    return np.random.choice(cls.actions, p=strategy)




class CFR:


  def __init__(self, game: Game):
    self.game = game
    self.actions = np.array(self.game.actions)
    shape = self.actions.shape
    self.regret_sum = np.zeros(shape)
    self.strategy = game.default_strategy
    self.strategy_sum = np.zeros(shape)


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


rps_trainer = CFR(RockPaperScissors)
strat = rps_trainer.train(1000, opp_strategy=[0.6, 0.2, 0.2])
print(strat)