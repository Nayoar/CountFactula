from dataclasses import dataclass
from itertools import permutations

from cfr.game import GameState, InfoSet


class KuhnGameState(GameState):

  def __init__(
    self,
    card1: int | None = None,
    card2: int | None = None,
    history: str = ""
  ):
    self.card1 = card1
    self.card2 = card2
    self.history = history

  def is_terminal(self) -> bool:
    return self.history in ["PP", "PBP", "PBB", "BP", "BB"]

  def is_chance_node(self) -> bool:
    return self.card1 is None and self.card2 is None

  def chance_outcomes(self) -> dict:
    if not self.is_chance_node():
      raise ValueError("Not a chance node")

    return {
      hands: 1/6 
      for hands in permutations([1, 2, 3], 2)
    }

  def current_player(self) -> int:
    if self.is_terminal():
      raise ValueError("Terminal state has no current player")
    if self.is_chance_node():
      raise ValueError("Chance node has no current player")

    return 1 + len(self.history) % 2

  def legal_actions(self) -> list:
    if self.is_terminal():
      raise ValueError("Terminal state has no legal actions")
    if self.is_chance_node():
      raise ValueError("Chance node has no legal actions")

    return ["P", "B"]

  def infoset(self):
    if self.is_terminal():
      raise ValueError("Terminal state has no infoset")
    if self.is_chance_node():
      raise ValueError("Chance node has no infoset")

    card = self.card1 if self.current_player() == 1 else self.card2
    return KuhnInfoSet(
      player=self.current_player(),
      card=card,
      history=self.history
    )

  def next_state(self, action) -> GameState:
    if self.is_terminal():
      raise ValueError("Terminal state has no next state")
    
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
    if not self.is_terminal():
      raise ValueError("Non-terminal state has no outcome")

    if self.history == "PP":
      return 1 if self.card1 > self.card2 else -1

    if self.history == "PBP":
      return -1 if player == 1 else 1

    if self.history in ["PBB", "BB"]:
      return 2 if self.card1 > self.card2 else -2

    if self.history == "BP":
      return 1 if player == 1 else -1

  def __str__(self):
    if self.is_chance_node():
      return "Chance node"

    if self.is_terminal():
      return f"Terminal state: {self.history}; Outcome: {self.outcome(1)}"

    return f"State: {self.history}; Infoset: [{self.infoset()}]"


@dataclass
class KuhnInfoSet(InfoSet):
  card: int
  history: str

  def __hash__(self):
    return hash((self.player, self.card, self.history))

  def __str__(self):
    return f"Player: {self.player}; Card: {self.card}; History: {self.history}"