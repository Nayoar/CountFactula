from dataclasses import dataclass
import itertools
import random


@dataclass
class KuhnGameState:
  card1: int
  card2: int
  history: str = ""

  @property
  def player(self) -> int:
    return 1 + len(self.history) % 2

  def is_terminal(self) -> bool:
    return self.history in ["PP", "PBP", "PBB", "BP", "BB"]

  def outcome(self, i: int = 1) -> int | None:
    player = 1 if i == 1 else -1
    if self.is_terminal():
      if self.history == "PBP":
        return -player
      elif self.history == "BP":
        return player
      elif self.history == "PP":
        return player if self.card1 > self.card2 else -player
      else:
        return 2*player if self.card1 > self.card2 else -2*player
    return None

  @property
  def infoset(self) -> KuhnInfoSet:
    return KuhnInfoSet(
      card1=self.card1,
      card2=self.card2,
      history=self.history
    )

  def _probability(
    self,
    strategy: KuhnStrategy,
    cf: bool = False,
    start: int = 0
  ) -> float:
    P = 1.0
    for t in range(start, len(self.history)):
      if cf and (len(self.history) - t) % 2 == 0:
        continue
      infoset = KuhnInfoSet(
        card1 = self.card1,
        card2 = self.card2,
        history=self.history[:t]
      )
      P *= strategy[infoset][self.history[t]]
    return P

  def probability(self, strategy: KuhnStrategy) -> float:
    return self._probability(strategy, cf=False)
  
  def cf_probability(self, strategy: KuhnStrategy) -> float:
    return self._probability(strategy, cf=True) / 6

  def endings(self) -> list[KuhnGameState]:
    terminal_states = []
    for future in ["", "P", "B", "PP", "PB", "BP", "BB", "PBP", "PBB"]:
      state = KuhnGameState(
        card1=self.card1,
        card2=self.card2,
        history=self.history + future
      )
      if state.is_terminal():
        terminal_states.append(state)
    return terminal_states

  def cf_value(self, strategy: KuhnStrategy) -> float:
    v = 0.0
    for ending in self.endings():
      v += ending._probability(strategy, start=len(self.history)) * ending.outcome(self.player)
    return v * self.cf_probability(strategy)

  def regret(self, strategy: KuhnStrategy, action: str) -> float:
    return self.cf_value(strategy.forced(self.infoset, action)) - self.cf_value(strategy)

  def __add__(self, action: str) -> KuhnGameState:
    return KuhnGameState(
      card1=self.card1,
      card2=self.card2,
      history=self.history + action
    )


@dataclass
class KuhnInfoSet:
  card1: int | None = None
  card2: int | None = None
  history: str = ""

  @property
  def player(self) -> int:
    return 1 + len(self.history) % 2

  def gamestates(self) -> list[KuhnGameState]:
    states = []
    for oppcard in [1, 2, 3]:
      if len(self.history) % 2 == 0:
        if oppcard == self.card1:
          continue
        states.append(KuhnGameState(
          card1=self.card1,
          card2=oppcard,
          history=self.history
        ))
      else:
        if oppcard == self.card2:
          continue
        states.append(KuhnGameState(
          card1=oppcard,
          card2=self.card2,
          history=self.history
        ))
    return states

  def is_terminal(self) -> bool:
    return all(state.outcome() is not None for state in self.gamestates())

  def probability(self, strategy: KuhnStrategy) -> float:
    return sum(state.probability(strategy) for state in self.gamestates())

  def regret(self, strategy: KuhnStrategy, action: str) -> float:
    return sum(state.regret(strategy, action) for state in self.gamestates())

  def own_probability(self, strategy: KuhnStrategy) -> float:
    if self.history == "PB":
      initial = KuhnInfoSet(card1=self.card1, history="")
      return strategy[initial]["P"]
    return 1.0

  def __str__(self) -> str:
    return str(self.card2 if len(self.history)%2 else self.card1) + self.history


def get_all_nonterminal_infosets() -> list[KuhnInfoSet]:
  infosets = []
  for card in [1, 2, 3]:
    infosets += [
      KuhnInfoSet(card1=card, history=""),
      KuhnInfoSet(card1=card, history="PB"),
      KuhnInfoSet(card2=card, history="P"),
      KuhnInfoSet(card2=card, history="B")
    ]
  return infosets

def get_all_terminal_infosets() -> list[KuhnInfoSet]:
  infosets = []
  for card in [1, 2, 3]:
    infosets += [
      KuhnInfoSet(card1=card, history="PP"),
      KuhnInfoSet(card1=card, history="BP"),
      KuhnInfoSet(card1=card, history="BB"),
      KuhnInfoSet(card2=card, history="PBP"),
      KuhnInfoSet(card2=card, history="PBB")
    ]


class KuhnData:

  def __init__(self, data: list[list] | None = None, default_weight: float = 0):
    if data is None:
      self.data = {str(infoset): {"P": default_weight, "B": default_weight} for infoset in get_all_nonterminal_infosets()}
    else:
      self.data = {str(infoset): weights for infoset, weights in data}

  def __iadd__(self, other: KuhnData) -> KuhnData:
    for infoset, strat in other.data.items():
      for action in strat:
        self.data[infoset][action] += strat[action]
    return self

  def zeroclip(self):
    for infoset, strat in self.data.items():
      for action in strat:
        self[infoset][action] = max(0, strat[action])

  def __getitem__(self, infoset: KuhnInfoSet) -> dict:
    return self.data[str(infoset)]

  def __setitem__(self, infoset: KuhnInfoSet, weights: dict):
    self.data[str(infoset)] = weights

  def __str__(self) -> str:
    return "\n".join(f"{k}: {v}" for k, v in self.data.items())


class KuhnStrategy(KuhnData):

  def __init__(self, data: list[list] | None = None, default_weight: float = 0.5):
    super().__init__(data, default_weight)

  def play(self, infoset: KuhnInfoSet) -> str:
    strat = self.data[str(infoset)]
    actions = list(strat.keys())
    weights = list(strat.values())
    return random.choices(actions, weights)[0]

  def forced(self, infoset: KuhnInfoSet, action: str) -> KuhnStrategy:
    data = self.data.copy()
    data[str(infoset)] = {"P": 0, "B": 0}
    data[str(infoset)][action] = 1
    return KuhnStrategy(data.items())

  def expected_value(self) -> float:
    ev = 0.0
    for card1 in [1, 2, 3]:
      for card2 in [1, 2, 3]:
        if card1 == card2:
          continue
        state = KuhnGameState(card1=card1, card2=card2, history="")
        for ending in state.endings():
          ev += ending.probability(self) * ending.outcome(1) / 6
    return ev

  def best_response(self, player: int) -> KuhnStrategy:
    new_strategy = KuhnStrategy(default_weight=0)
    best_value = float("-inf") if player == 1 else float("inf")
    
    infosets = []
    for infoset in get_all_nonterminal_infosets():
      if infoset.player != player:
        new_strategy[infoset] = self[infoset]
      else:
        infosets.append(infoset)

    for actions in itertools.product([{"P": 1, "B": 0}, {"P": 0, "B": 1}], repeat=6):
      test_strategy = KuhnStrategy(data=new_strategy.data.items())
      for infoset, action in zip(infosets, actions):
        test_strategy[infoset] = action
      test_value = test_strategy.expected_value()
      if (player == 1 and test_value > best_value) or (player == 2 and test_value < best_value):
        best_value = test_value
        new_strategy = test_strategy

    return new_strategy

  def best_response_value(self, player: int) -> float:
    return self.best_response(player).expected_value() * (1 if player == 1 else -1)

  @property
  def exploitability(self) -> float:
    b1 = self.best_response_value(1)
    b2 = self.best_response_value(2)
    return (b1 + b2) / 2



class KuhnCFR:

  def __init__(self):
    self.regrets_sum = KuhnData()
    self.strategy_sum = KuhnData()
    self.strategy = KuhnStrategy()


  def update_strategy(self, player: int = None):
    new_strategy = KuhnStrategy()
    for infoset in get_all_nonterminal_infosets():
      regrets = self.regrets_sum[infoset]
      if player is not None and infoset.player != player:
        new_strategy[infoset] = self.strategy[infoset]
        continue
      positive_regrets = {action: max(0, regret) for action, regret in regrets.items()}
      total_positive_regret = sum(positive_regrets.values())
      if total_positive_regret > 0:
        new_strategy[infoset] = {action: regret / total_positive_regret for action, regret in positive_regrets.items()}
      else:
        new_strategy[infoset] = {"P": 0.5, "B": 0.5}
    self.strategy = new_strategy


  def train(self, iterations: int):

    infosets = get_all_nonterminal_infosets()

    for t in range(iterations):
      regrets = KuhnData()

      for infoset in infosets:
        reach = infoset.own_probability(self.strategy)
        for action in ["P", "B"]:
          regrets[infoset][action] = infoset.regret(self.strategy, action)
          self.strategy_sum[infoset][action] += reach * self.strategy[infoset][action]

      self.regrets_sum += regrets
      self.update_strategy()


  def get_average_strategy(self) -> KuhnStrategy:
    average_strategy = KuhnStrategy()
    for infoset in get_all_nonterminal_infosets():
      weights = self.strategy_sum[infoset]
      total_weight = sum(weights.values())

      for action, weight in weights.items():
        average_strategy[infoset][action] = weight / total_weight if total_weight > 0 else 0.5

    return average_strategy

  @property
  def exploitability(self) -> float:
    return self.get_average_strategy().exploitability


class KuhnCFRPlus(KuhnCFR):

  def __init__(self):
    super().__init__()
    self.iterations = 0

  def train(self, iterations: int):
    infosets = get_all_nonterminal_infosets()
  
    for t in range(iterations):
      self.iterations += 1
      for player in [1, 2]:
        for infoset in infosets:
          if infoset.player != player:
            continue

          reach = infoset.own_probability(self.strategy)
          for action in ["P", "B"]:
            regret = infoset.regret(self.strategy, action)
            self.regrets_sum[infoset][action] = max(0, self.regrets_sum[infoset][action] + regret)
            self.strategy_sum[infoset][action] += self.iterations * reach * self.strategy[infoset][action]

        self.update_strategy(player)


class KuhnCFRRecursive(KuhnCFRPlus):

  def __init__(self):
    super().__init__()
    self.instantaneous_regrets = KuhnData()

  def cfr(
    self,
    state: KuhnGameState,
    updating_player: int,
    reach1: float = 1.0,
    reach2: float = 1.0
  ) -> float:
    if state.is_terminal():
      return state.outcome()

    player = state.player
    infoset = state.infoset
    strategy = self.strategy[infoset]
    action_values = {"P": 0.0, "B": 0.0}

    for action in ["P", "B"]:
      probability = strategy[action]
      next_state = state + action

      action_values[action] = self.cfr(
        next_state,
        updating_player,
        reach1 * (probability if player == 1 else 1),
        reach2 * (probability if player == 2 else 1)
      )

    node_value = sum(strategy[action] * action_values[action] for action in ["P", "B"])

    if player == updating_player:
      for action in ["P", "B"]:
        difference = action_values[action] - node_value
        if player == 1:
          regret = reach2 * difference / 6
        else:
          regret = -reach1 * difference / 6
        self.instantaneous_regrets[infoset][action] += regret

    return node_value


  def train(self, iterations: int):
    infosets = get_all_nonterminal_infosets()

    for t in range(iterations):
      self.iterations += 1

      for player in [1, 2]:
        self.instantaneous_regrets = KuhnData()
        for card1 in [1, 2, 3]:
          for card2 in [1, 2, 3]:
            if card1 == card2:
              continue
            state = KuhnGameState(card1, card2)
            self.cfr(state, player)
        self.regrets_sum += self.instantaneous_regrets
        self.regrets_sum.zeroclip()

        for infoset in infosets:
          if infoset.player != player:
            continue

          reach = infoset.own_probability(self.strategy)
          for action in ["P", "B"]:
            self.strategy_sum[infoset][action] += self.iterations * reach * self.strategy[infoset][action]

        self.update_strategy(player)