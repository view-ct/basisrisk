import numpy as np,pytest
import missing_days as m

@pytest.fixture(scope='module')
def seasons(): return m.complete_seasons()

def test_complete_seasons_and_scaling(seasons):
    days,labels=seasons
    assert days.shape==(44,123) and tuple(sum(n==s for n,_ in labels) for s in m.STATIONS)==m.COUNTS
    totals=days.sum(1)
    means=[totals[[n==s for n,_ in labels]].mean() for s in m.STATIONS]
    assert np.allclose(means,means[0])

def test_fast_values_equal_season_index(seasons):
    assert m.check_fast(*seasons)<=1e-9

def test_nothing_taken_away_changes_nothing(seasons):
    m.check_nothing_taken(seasons[0],records=2)

def test_days_taken_and_filled(seasons):
    days=seasons[0]
    s,_,gone=m.draw(np.random.default_rng(1),days)
    for (N,way),g in gone.items():
        k=g.sum(1)
        assert (k>0).sum()==15 and k.max()<=N
        assert np.array_equal(k,gone[N,'scattered'].sum(1))
    g=gone[10,'wettest']; i=int(np.argmax(g.sum(1)))
    assert days[s][i][g[i]].min()>=days[s][i][~g[i]].max()
    assert np.allclose(m.treated(days[s],g,'mean')[i][g[i]],days[s][i][~g[i]].mean())
    assert (m.treated(days[s],g,'zero')[g]==0).all()
