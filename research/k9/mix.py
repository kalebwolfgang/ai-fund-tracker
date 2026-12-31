"""The report mix of the recipe by script, saved for the tests of k9 (it doesn't depend on the news).      cd research; python k9/mix.py      makes /tmp/k9_mix.pkl"""
import pickle
A_ = open("autopsy.py").read(); exec(A_[:A_.index("s0 = rec(rep=False); RD = ready")])
pickle.dump(dict(mix=mix_(OLD, r2_), read=OLD, raw={k: pct(np.where(OLD, r2_[k][D[:, None], cj], np.nan)) for k in r2_}), open("/tmp/k9_mix.pkl", "wb")); print("saved", OLD.sum())
