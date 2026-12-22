from abc import ABC, abstractmethod
from dataclasses import dataclass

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


@dataclass
class InfoSet(ABC):
  player: int

  @abstractmethod
  def __hash__(self):
    pass