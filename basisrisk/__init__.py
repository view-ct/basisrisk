"""Rainfall indices, index insurance contract and permutation test."""
from .indices import NAMES,longest_dry,indices,pentads
from .contract import payout,terms,premium,fitted_total_rain,fitted_run,bootstrap,wrong_payouts,compare
from .stats import panel_test
from .userdata import read_rain,read_loss,season_index,run_contract
from .score import judged_payments,ceiling_payments,gains,score,worst_years,hit_score
