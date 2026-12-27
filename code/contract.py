"""The contract code lives in basisrisk/contract.py; scripts keep importing it from here."""
import numpy as np,pandas as pd
from scipy import stats,optimize
from basisrisk.contract import payout,terms,premium,fitted_total_rain,fitted_run,bootstrap,wrong_payouts,compare
