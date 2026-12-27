import os,subprocess,sys
import numpy as np
from basisrisk import NAMES,indices,payout

def test_import_from_another_folder(tmp_path):
    env={k:v for k,v in os.environ.items() if k!='PYTHONPATH'}
    subprocess.run([sys.executable,'-c','import basisrisk'],cwd=tmp_path,env=env,check=True)

def test_five_indices_by_hand():
    # July-August 20 mm each period, but periods 3-5 (index 3..5) are 0; September 30 mm; October 5,5,5,40,2,2
    x=np.array([20,20,20,0,0,0,20,20,20,20,20,20, 30,30,30,30,30,30, 5,5,5,40,2,2],float)
    t=indices(x[None,:])
    # total: 9*20 + 6*30 + (15+40+4) = 180+180+59 = 419
    # driest 30 days (6 periods): October 5+5+5+40+2+2 = 59 (others: periods 0-5 give 60)
    # longest run under 10 mm: periods 3-5 (3) and 18-20 (3), so 3, given as -3
    # Sep-Oct: 180+59 = 239; October run under 10 mm: periods 18-20 = 3
    assert list(t[NAMES].iloc[0])==[419,59,-3,239,-3]
    assert list(t.index)==[0]

def test_year_labels():
    assert list(indices(np.zeros((44,24))).index)==list(range(1981,2025))
    assert list(indices(np.zeros((2,24)),years=[7,8]).index)==[7,8]

def test_payout_at_trigger_and_exit():
    assert payout(3.,3.,5.)==0 and payout(5.,3.,5.)==1
