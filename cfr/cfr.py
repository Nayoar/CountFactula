from cfr.game import GameState


class CFRData(dict):

  def ensure_present(self, infoset, default_keys, default_value):
    if infoset not in self:
      self[infoset] = {
        key: default_value
        for key in default_keys
      }

  def zeroclip(self):
    for infoset, strategy in self.items():
      for action in strategy:
        self[infoset][action] = max(0, strategy[action])

  def __iadd__(self, other: CFRData):
    for infoset, strategy in other.items():
      self.ensure_present(infoset, strategy.keys(), 0.0)
      for action, value in strategy.items():
        self[infoset][action] += value
    return self


class CFR:

  def __init__(self, Game: type[GameState]):
    self.Game = Game
    self.regrets_sum = CFRData()
    self.strategy_sum = CFRData()
    self.strategy = CFRData()
    self.iterations = 0
    self.instantaneous_regrets = CFRData()
    self.visited_infosets = set()


  def update_strategy(self, player: int | None = None):
    for infoset, regrets in self.regrets_sum.items():
      if player is not None and infoset.player != player:
        continue

      positive_regrets = {
        action: max(regret, 0)
        for action, regret in regrets.items()
      }
      total_positive_regret = sum(positive_regrets.values())

      if total_positive_regret > 0:
        self.strategy[infoset] = {
          action: regret / total_positive_regret
          for action, regret in positive_regrets.items()
        }
      else:
        self.strategy[infoset] = {
          action: 1 / len(positive_regrets)
          for action in positive_regrets
        }


  def get_average_strategy(self) -> dict:
    average_strategy = {}
    for infoset, strategy_sum in self.strategy_sum.items():
      total_strategy_sum = sum(strategy_sum.values())
      if total_strategy_sum > 0:
        average_strategy[infoset] = {
          action: strategy / total_strategy_sum
          for action, strategy in strategy_sum.items()
        }
      else:
        average_strategy[infoset] = {
          action: 1 / len(strategy_sum)
          for action in strategy_sum
        }
    return average_strategy


  @property
  def average_strategy(self) -> dict:
    return self.get_average_strategy()


  def cfr(
    self,
    state: GameState,
    updating_player: int,
    reach1: float = 1.0,
    reach2: float = 1.0,
    reach_chance: float = 1.0
  ) -> float:
    if state.is_terminal():
      return state.outcome()

    if state.is_chance_node():
      node_value = 0.0

      for action, probability in state.chance_outcomes().items():
        child_value = self.cfr(
          state.next_state(action),
          updating_player,
          reach1,
          reach2,
          reach_chance * probability
        )
        node_value += probability * child_value

      return node_value

    player = state.current_player()
    infoset = state.infoset()
    legal_actions = state.legal_actions()

    self.strategy.ensure_present(infoset, legal_actions, 1 / len(legal_actions))
    strategy = self.strategy[infoset]

    self.instantaneous_regrets.ensure_present(infoset, legal_actions, 0.0)

    action_values = {
      action: 0.0
      for action in legal_actions
    }

    for action in legal_actions:
      probability = strategy[action]

      action_values[action] = self.cfr(
        state.next_state(action),
        updating_player,
        reach1 * (probability if player == 1 else 1),
        reach2 * (probability if player == 2 else 1),
        reach_chance
      )

    node_value = sum(
      strategy[action] * action_values[action]
      for action in legal_actions
    )

    if player == updating_player:
      for action in legal_actions:
        difference = action_values[action] - node_value
        if player == 1:
          regret = reach_chance * reach2 * difference
        else:
          regret = -reach_chance * reach1 * difference

        self.instantaneous_regrets[infoset][action] += regret

      if infoset not in self.visited_infosets:
        reach = reach1 if player == 1 else reach2

        self.strategy_sum.ensure_present(infoset, legal_actions, 0.0)
        for action in legal_actions:
          self.strategy_sum[infoset][action] += self.iterations * reach * strategy[action]

        self.visited_infosets.add(infoset)

    return node_value


  def train(self, iterations: int):

    for _ in range(iterations):
      self.iterations += 1
      for player in [1, 2]:
        self.instantaneous_regrets = CFRData()
        self.visited_infosets = set()
        self.cfr(self.Game(), player)
        self.regrets_sum += self.instantaneous_regrets
        self.regrets_sum.zeroclip()

        self.update_strategy(player)