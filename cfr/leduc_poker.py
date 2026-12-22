from collections import Counter
from dataclasses import dataclass, replace
from itertools import permutations

from cfr.game import GameState, InfoSet


@dataclass
class LeducGameState(GameState):
  card1: int | None = None
  card2: int | None = None
  community_card: int | None = None

  history: tuple[str, ...] = ("",)
  contribution1: int = 1
  contribution2: int = 1

  def is_terminal(self) -> bool:
    if len(self.history[-1]) > 0 and self.history[-1][-1] == "F":
      return True
    if len(self.history) == 2 and self.history[-1] in ["CC", "RC", "RRC", "CRC", "CRRC"]:
      return True
    return False

  def is_chance_node(self) -> bool:
    return (
      self.card1 is None and self.card2 is None
    ) or (
      self.history[-1] in ["CC", "RC", "RRC", "CRC", "CRRC"] and self.community_card is None
    )

  def chance_outcomes(self) -> dict:
    if self.card1 is None and self.card2 is None:
      hands = Counter(permutations([1, 1, 2, 2, 3, 3], 2))
      return {
        hand: count / sum(hands.values())
        for hand, count in hands.items()
      }

    remaining_cards = [1, 1, 2, 2, 3, 3]
    remaining_cards.remove(self.card1)
    remaining_cards.remove(self.card2)
    return {
      card: count / 4
      for card, count in Counter(remaining_cards).items()
    }

  def current_player(self) -> int:
    return 1 + len(self.history[-1]) % 2

  def legal_actions(self) -> list:
    round = self.history[-1]
    if round == "" or round[-1] == "C":
      return ["C", "R"]
    if round[-2:] == "RR":
      return ["C", "F"]
    return ["C", "R", "F"]

  def infoset(self):
    card = self.card1 if self.current_player() == 1 else self.card2
    return LeducInfoSet(
      player=self.current_player(),
      private_card=card,
      community_card=self.community_card,
      history=self.history
    )

  def next_state(self, action) -> GameState:
    if self.is_chance_node():
      if self.card1 is None and self.card2 is None:
        card1, card2 = action
        return LeducGameState(
          card1=card1,
          card2=card2
        )
      else:
        return replace(
          self,
          community_card=action,
          history=self.history + ("",)
        )

    new_history = self.history[:-1] + (self.history[-1] + action,)
    new_state = replace(self, history=new_history)

    additional_contribution = 0
    to_call = abs(self.contribution1 - self.contribution2)
    increment = 2 * len(self.history)

    if action == "C":
      additional_contribution = to_call
    elif action == "R":
      additional_contribution = to_call + increment

    if self.current_player() == 1:
      new_state.contribution1 += additional_contribution
    else:
      new_state.contribution2 += additional_contribution

    return new_state

  def outcome(self, player: int = 1) -> float:

    if self.history[-1][-1] == "F":
      folded_player = 2 - len(self.history[-1]) % 2
      value = -self.contribution1 if folded_player == 1 else self.contribution2
      return value if player == 1 else -value

    strength1 = (self.card1 == self.community_card, self.card1)
    strength2 = (self.card2 == self.community_card, self.card2)

    if strength1 == strength2:
      return 0
    if strength1 > strength2:
      return self.contribution2 if player == 1 else -self.contribution2
    if strength2 > strength1:
      return -self.contribution1 if player == 1 else self.contribution1



@dataclass(frozen=True)
class LeducInfoSet(InfoSet):
  private_card: int
  community_card: int | None
  history: tuple[str, ...]