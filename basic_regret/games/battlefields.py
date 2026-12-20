import numpy as np

from basic_regret.games import Game


class Battlefields(Game):

  def __init__(self, S, N):
    self.S = S
    self.N = N
    self.actions = np.array(self._all_partitions(S, N))
    self.total_actions = np.size(self.actions, axis=0)
    self.default_strategy = np.ones(self.total_actions) / self.total_actions


  def _generate_all_partitions(self, n, k):
    if k == 1:
      yield (n,)
    else:
      for i in range(n + 1):
        for p in self._generate_all_partitions(n - i, k - 1):
          yield (i,) + p

  def _all_partitions(self, n, k):
    return list(self._generate_all_partitions(n, k))


  def get_outcome(self, me, opp):
    my_wins = (me > opp).sum()
    opp_wins = (opp > me).sum()
    if my_wins > opp_wins:
      return 1
    if opp_wins > my_wins:
      return -1
    return 0