from time import perf_counter

from cfr_tests.kuhn_poker.kuhn_cfr import KuhnCFRPlus, KuhnCFRRecursive

N = 1000

cfr1 = KuhnCFRPlus()
start = perf_counter()
cfr1.train(N)
elapsed = perf_counter() - start
print("ORIGINAL CFR+ IMPLEMENTATION")
print(f"Training time ({N} iterations): {elapsed} seconds")
print("Exploitability:", cfr1.exploitability)
print("Average strategy:")
print(cfr1.get_average_strategy())

cfr2 = KuhnCFRRecursive()
start = perf_counter()
cfr2.train(N)
elapsed = perf_counter() - start
print("RECURSIVE CFR+ IMPLEMENTATION")
print(f"Training time ({N} iterations): {elapsed} seconds")
print("Exploitability:", cfr2.exploitability)
print("Average strategy:")
print(cfr2.get_average_strategy())