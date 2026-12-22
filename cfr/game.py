from abc import ABC, abstractmethod
from dataclasses import dataclass
from functools import wraps
from typing import final

@dataclass
class GameState(ABC):

  @abstractmethod
  def is_terminal(self) -> bool:
    pass

  @abstractmethod
  def is_chance_node(self) -> bool:
    pass

  @abstractmethod
  def chance_outcomes(self) -> dict:
    pass

  @abstractmethod
  def current_player(self) -> int:
    pass

  @abstractmethod
  def legal_actions(self) -> list:
    pass

  @abstractmethod
  def infoset(self):
    pass

  @abstractmethod
  def next_state(self, action) -> GameState:
    pass

  @abstractmethod
  def outcome(self, player: int) -> float:
    pass

  @final
  def expected_value(self, strategy: dict) -> float:
    if self.is_terminal():
      return self.outcome()

    if self.is_chance_node():
      probabilities = self.chance_outcomes()
    else:
      probabilities = strategy[self.infoset()]

    return sum(
      probability * self.next_state(action).expected_value(strategy)
      for action, probability in probabilities.items()
    )


  def __init_subclass__(cls, *args, **kwargs):
    super().__init_subclass__(*args, **kwargs)

    checks = {
      "chance_outcomes": [(
        lambda self: self.is_chance_node(),
        "Not a chance node"
      )],
      "current_player": [(
        lambda self: not self.is_terminal(),
        "Terminal state has no current player"
      ), (
        lambda self: not self.is_chance_node(),
        "Chance node has no current player"
      )],
      "legal_actions": [(
        lambda self: not self.is_terminal(),
        "Terminal state has no legal actions"
      ), (
        lambda self: not self.is_chance_node(),
        "Chance node has no legal actions"
      )],
      "infoset": [(
        lambda self: not self.is_terminal(),
        "Terminal state has no infoset"
      ), (
        lambda self: not self.is_chance_node(),
        "Chance node has no infoset"
      )],
      "next_state": [(
        lambda self: not self.is_terminal(),
        "Terminal state has no next state"
      )],
      "outcome": [(
        lambda self: self.is_terminal(),
        "Non-terminal state has no outcome"
      )]
    }

    def make_wrapper(original, checks):
      @wraps(original)
      def wrapper(self, *args, **kwargs):
        for check, message in checks:
          if not check(self):
            raise ValueError(message)
        return original(self, *args, **kwargs)
      return wrapper

    for method, checks in checks.items():
      original = getattr(cls, method)
      setattr(cls, method, make_wrapper(original, checks))


@dataclass(frozen=True)
class InfoSet(ABC):
  player: int

  @abstractmethod
  def __hash__(self):
    pass