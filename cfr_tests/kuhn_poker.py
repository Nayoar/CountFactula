from dataclasses import dataclass
import random


@dataclass
class KuhnGameState:
  card1: int
  card2: int
  history: str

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
      P *= strategy.get(infoset)[self.history[t]]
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
    return self.cf_value(strategy.forced(self.infoset(), action)) - self.cf_value(strategy)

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
      return strategy.get(initial)["P"]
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

  def get(self, infoset: KuhnInfoSet) -> dict:
    return self.data[str(infoset)]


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


class KuhnCFR:

  def __init__(self):
    self.regrets_sum = KuhnData()
    self.strategy_sum = KuhnData()
    self.strategy = KuhnStrategy()


  def update_strategy(self):
    new_strategy = KuhnStrategy()
    for infoset, regrets in self.regrets_sum.data.items():
      positive_regrets = {action: max(0, regret) for action, regret in regrets.items()}
      total_positive_regret = sum(positive_regrets.values())
      if total_positive_regret > 0:
        new_strategy.data[infoset] = {action: regret / total_positive_regret for action, regret in positive_regrets.items()}
      else:
        new_strategy.data[infoset] = {"P": 0.5, "B": 0.5}
    self.strategy = new_strategy


  def train(self, iterations: int):

    infosets = get_all_nonterminal_infosets()

    for t in range(iterations):
      regrets = KuhnData()

      for infoset in infosets:
        reach = infoset.own_probability(self.strategy)
        for action in ["P", "B"]:
          regrets.get(infoset)[action] = infoset.regret(self.strategy, action)
          self.strategy_sum.get(infoset)[action] += reach * self.strategy.get(infoset)[action]

      self.regrets_sum += regrets
      self.update_strategy()


  def get_average_strategy(self) -> KuhnStrategy:
    average_strategy = KuhnStrategy()
    for infoset in get_all_nonterminal_infosets():
      weights = self.strategy_sum.get(infoset)
      total_weight = sum(weights.values())

      for action, weight in weights.items():
        average_strategy.get(infoset)[action] = weight / total_weight if total_weight > 0 else 0.5

    return average_strategy


  def expected_value(self, strategy: KuhnStrategy) -> float:
    ev = 0.0
    for card1 in [1, 2, 3]:
      for card2 in [1, 2, 3]:
        if card1 == card2:
          continue
        state = KuhnGameState(card1=card1, card2=card2, history="")
        for ending in state.endings():
          ev += ending.probability(strategy) * ending.outcome(1) / 6
    return ev