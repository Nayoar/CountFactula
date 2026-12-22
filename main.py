from cfr import CFR
from cfr.kuhn_poker import KuhnGameState

cfr = CFR(KuhnGameState)
cfr.train(1000)

strat = cfr.get_average_strategy()
for infoset, strategy in strat.items():
  print(f"{infoset.card}{infoset.history} {strategy}")