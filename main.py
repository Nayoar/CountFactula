import random

from cfr_tests.kuhn_poker.kuhn_cfr import KuhnGameState, KuhnCFRPlus

def run_game(strategy):
  card1, card2 = random.sample([1, 2, 3], k=2)
  game = KuhnGameState(card1, card2)
  while not game.is_terminal():
    action = strategy.play(game.infoset)
    game.history += action
  return game.outcome()


N = 1000
cfr = KuhnCFRPlus()
print(f"Training for {N} iterations...")
cfr.train(N)
print("Done!")
print("Exploitability:", round(cfr.exploitability, 8))
strategy = cfr.get_average_strategy()


M = 1_000_000
utility = 0
print(f"Running {M} games...")
for i in range(M):
  utility += run_game(strategy)
print("Done!")
print("Average payout:", utility / M)