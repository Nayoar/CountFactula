from dataclasses import dataclass
from itertools import permutations

from cfr.game import GameState, InfoSet


@dataclass
class KuhnGameState(GameState):
  card1: int | None = None
  card2: int | None = None
  history: str = ""

  def is_terminal(self) -> bool:
    return self.history in ["PP", "PBP", "PBB", "BP", "BB"]

  def is_chance_node(self) -> bool:
    return self.card1 is None and self.card2 is None

  def chance_outcomes(self) -> dict:
    return {
      hands: 1/6 
      for hands in permutations([1, 2, 3], 2)
    }

  def current_player(self) -> int:
    return 1 + len(self.history) % 2

  def legal_actions(self) -> list:
    return ["P", "B"]

  def infoset(self):
    card = self.card1 if self.current_player() == 1 else self.card2
    return KuhnInfoSet(
      player=self.current_player(),
      card=card,
      history=self.history
    )

  def next_state(self, action) -> GameState:
    if self.is_chance_node():
      card1, card2 = action
      return KuhnGameState(
        card1=card1,
        card2=card2,
        history=""
      )

    return KuhnGameState(
      card1=self.card1,
      card2=self.card2,
      history=self.history + action
    )

  def outcome(self, player: int = 1) -> float:
    if self.history == "PP":
      value = 1 if self.card1 > self.card2 else -1
    if self.history == "PBP":
      value = -1
    if self.history in ["PBB", "BB"]:
      value = 2 if self.card1 > self.card2 else -2
    if self.history == "BP":
      value = 1

    return value if player == 1 else -value

  def __str__(self):
    if self.is_chance_node():
      return "Chance node"

    if self.is_terminal():
      return f"Terminal state: {self.history}; Outcome: {self.outcome(1)}"

    return f"State: {self.history}; Infoset: [{self.infoset()}]"


@dataclass(frozen=True)
class KuhnInfoSet(InfoSet):
  card: int
  history: str