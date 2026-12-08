import numpy as np

rng = np.random.default_rng()


class Game:

  def __init__(self):
    self.actions = np.array([])
    self.default_strategy = np.array([])

  def get_outcome(self, me, opp):
    return 0

  def get_regrets(self, me, opp):
    return np.array([
      self.get_outcome(a, opp) - self.get_outcome(me, opp) for a in self.actions
    ])
  
  def play(self, strategy):
    return rng.choice(self.actions, p=strategy, axis=0)