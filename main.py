import matplotlib.pyplot as plt

from cfr_tests.kuhn_poker.kuhn_cfr import KuhnCFR, KuhnCFRPlus

cfr = KuhnCFR()
cfrplus = KuhnCFRPlus()

cfr_values = []
cfrplus_values = []

for i in range(100):
  print(i)
  cfr.train(100)
  cfrplus.train(100)
  cfr_values.append(cfr.exploitability)
  cfrplus_values.append(cfrplus.exploitability)

plt.plot(range(100, 10001, 100), cfr_values, label="CFR", color="blue")
plt.plot(range(100, 10001, 100), cfrplus_values, label="CFR+", color="red")
plt.xlabel("Iterations")
plt.ylabel("Exploitability")
plt.show()