import matplotlib.pyplot as plt

from cfr import CFR
from cfr.leduc_poker import LeducGameState

cfr = CFR(LeducGameState)
values = []
for i in range(100):
  cfr.train(10)
  values.append(LeducGameState().expected_value(cfr.average_strategy))

plt.plot(range(10, 1001, 10), values)
plt.axhline(-0.0856, color="red", linestyle="--")
plt.xlabel("Iterations")
plt.ylabel("Expected Value")
plt.show()