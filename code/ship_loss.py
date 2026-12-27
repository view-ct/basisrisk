"""Plan P24: writes basisrisk/data/training_loss.csv, the loss of the nine training provinces and Nakhon Ratchasima only.
usage: ship_loss.py   (from the repository root)"""
from panel import R,TRAIN,KORAT,Y
from units import unit_loss

def training_loss():
    """province, year, loss (percent); missing years left out."""
    units={en:((en,),(th,)) for th,en in {**TRAIN,**KORAT}.items()}
    L=unit_loss(units)
    out=L.rename_axis(index='year',columns='province').unstack().dropna().rename('loss').reset_index()
    return out[['province','year','loss']]

if __name__=='__main__':
    training_loss().to_csv(R/'basisrisk/data/training_loss.csv',index=False,float_format='%.6f',lineterminator='\n')
