import sys,pathlib,numpy as np,pytest
sys.path.insert(0,str(pathlib.Path(__file__).parents[1]/'code'))
import contract_final

@pytest.mark.parametrize('have',[(),('freeze',),('opening',)])
def test_open_refuses_when_a_file_is_absent(monkeypatch,tmp_path,have):
    for name in have: (tmp_path/name).write_text('x')
    monkeypatch.setattr(contract_final,'FREEZE',tmp_path/'freeze')
    monkeypatch.setattr(contract_final,'OPENING',tmp_path/'opening')
    monkeypatch.setattr(contract_final,'report',lambda *a:pytest.fail('held-out data used'))
    with pytest.raises(SystemExit,match='refused'): contract_final.main('open')

def test_unknown_loss_is_left_out():
    loss=np.arange(44,dtype=float); loss[43]=np.nan
    pay=np.zeros(44); pay[43]=1
    row=contract_final.unit_row(pay,loss)
    assert row['known_years']==43 and row['damaged9']==9 and row['paid']==0 and row['hit9']==0
    assert row['burn_cost']==pytest.approx(1/44)

def test_money_share_by_hand():
    loss=np.arange(44,dtype=float)                       # 9 worst are years 35..43; above 10% are years 11..43
    pay=np.zeros(44); pay[0]=.5; pay[20]=.3; pay[40]=.2
    row=contract_final.unit_row(pay,loss)
    assert row['money_share9']==pytest.approx(.2) and row['money_share10']==pytest.approx(.5)
    assert np.isnan(contract_final.unit_row(np.zeros(44),loss)['money_share9'])
