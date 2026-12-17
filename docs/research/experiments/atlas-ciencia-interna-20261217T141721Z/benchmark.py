"""MFC 0.3 — four synthetic discriminability benchmarks; no physical data."""
import json
import numpy as np
from scipy.special import expit
from scipy.stats import t as student_t

SEED = 20261217

def phases(rng):
    q0 = rng.uniform(-2, 2, 2000)
    rows = []
    for r in (-1., 1.):
        q = q0.copy()
        for _ in range(1000):
            q -= .03 * (q**3 - r*q)
        rows.append(dict(r=r, n=len(q), mean_abs=float(np.abs(q).mean()),
                         fraction_at_zero=float((np.abs(q)<1e-6).mean()),
                         fraction_at_unit=float((np.abs(np.abs(q)-1)<1e-6).mean())))
    return rows

def memories(rng):
    n=10000
    v=rng.normal(1.5,.35,n)
    feedback=0.2
    alpha=.55
    # The same predicted reduction at training; different transfer to new context.
    shifted=v+alpha*(feedback-v)
    inhibition=v-shifted
    # No reactivation: overwrite not enabled. Retrieval-only: no prediction error.
    cases={"baseline":(v,v),"context_only":(v,v),"retrieval_only":(v,v),
           "overwrite":(shifted,shifted),"inhibitory_learning":(v-inhibition,v)}
    return {"n":n,"alpha":alpha,"target":feedback,
            "scores":{k:dict(training=float(expit(a).mean()),new_context=float(expit(b).mean()))
                      for k,(a,b) in cases.items()},
            "max_training_difference":float(np.max(np.abs(shifted-(v-inhibition))))}

def regress(y, cols):
    design=np.column_stack([np.ones(len(y)),*cols])
    b, *_=np.linalg.lstsq(design,y,rcond=None)
    res=y-design@b
    dof=len(y)-design.shape[1]
    se=np.sqrt((res@res/dof)*np.linalg.inv(design.T@design)[1,1])
    return float(b[1]),float(2*student_t.sf(abs(b[1]/se),dof))

def solar(rng):
    rows=[]
    n=300
    reps=2000
    for k in (0.,.2):
        result={name:[] for name in ("naive","adjust_true_driver","adjust_noisy_proxy")}
        for _ in range(reps):
            s=rng.normal(size=n)
            x=s+rng.normal(size=n)
            y=s+k*x+rng.normal(size=n) # pairs index X(t-1), Y(t), S(t-1)
            proxy=s+rng.normal(size=n)
            for label,cols in (("naive",[x]),("adjust_true_driver",[x,s]),("adjust_noisy_proxy",[x,proxy])):
                result[label].append(regress(y,cols))
        rows.append(dict(kappa=k,n=n,reps=reps,methods={name:dict(mean_beta=float(np.mean(np.array(vals)[:,0])),
              rejection=float(np.mean(np.array(vals)[:,1]<.05))) for name,vals in result.items()}))
    return rows

def layers(rng):
    X=rng.normal(size=(4,2000))
    A=rng.normal(size=(8,4))
    R,_=np.linalg.qr(rng.normal(size=(4,4)))
    Y=A@X
    Y2=(A@R.T)@(R@X)
    # A fifth hidden variable can be unobservable in the measurements.
    Y3=np.column_stack([A,np.zeros(8)])@np.vstack([X,rng.normal(size=(1,2000))])
    return {"observed_channels":8,"latent_dimensions":4,"samples":2000,
            "rotation_max_delta":float(np.max(np.abs(Y-Y2))),
            "extra_hidden_state_max_delta":float(np.max(np.abs(Y-Y3)))}

def run():
    rng=np.random.default_rng(SEED)
    return dict(version="0.3",seed=SEED,classification="synthetic_only",phase=phases(rng),
                memory=memories(rng),common_driver=solar(rng),latent_layers=layers(rng))
if __name__=="__main__":
    print(json.dumps(run(),indent=2,sort_keys=True))
