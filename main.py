from matplotlib import pyplot as plt

from cfr import CFR
from cfr.leduc_poker import LeducGameState
from cfr.exploitability import exploitability

cfr = CFR(LeducGameState)
values = []
for i in range(200):
  cfr.train(10)
  print(i+1)
  values.append(exploitability(LeducGameState(), cfr.average_strategy))

plt.plot(range(10, 2010, 10), values)
plt.yscale("log")
plt.xlabel("Iterations")
plt.ylabel("Exploitability")
plt.show()