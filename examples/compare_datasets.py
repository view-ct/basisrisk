"""How to compare two rainfall datasets as insurance indices. Made-up data only; reads no file."""
import numpy as np
import pandas as pd
from basisrisk import indices, compare

YEARS = np.arange(1, 45)                                   # 44 made-up years
rng = np.random.default_rng(0)
dataset_a = rng.gamma(1.5, 30, size=(44, 24))              # mm in 24 five-day periods, July-October
dataset_b = dataset_a * 0.85 * rng.lognormal(0, 0.3, size=(44, 24))  # drier, noisy copy of a


def dryness(rain):
    """Driest 30 days. `indices` gives lower = drier; `compare` wants larger = drier."""
    return -indices(rain, years=YEARS)['I2_driest30d'].to_numpy()


a, b = dryness(dataset_a), dryness(dataset_b)
# Made-up loss: noise plus a part that grows when the driest 30 days of dataset_a are drier.
loss = rng.normal(10, 3, size=44) + 5 * (a - a.mean()) / a.std()
damaged = np.zeros(44, bool)
damaged[np.argsort(loss)[-9:]] = True                      # the 9 largest losses

# `compare` sets terms on the same years it judges. The project's own comparison
# (code/contract_final.py) uses leave-one-year-out terms instead.
table = compare({'dataset_a': a, 'dataset_b': b}, damaged, 'dataset_a')

print('Made-up data. This shows how to run the comparison, not a result.')
with pd.option_context('display.width', 200):
    print(table.round(3).to_string(index=False))
