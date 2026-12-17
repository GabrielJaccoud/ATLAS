"""MFC 0.2 purely synthetic test of conditional two-domain model, energy accounting and adaptation."""
import json
import numpy as np
from scipy.stats import t
rng=np.random.default_rng(2026121702)
R=4000
N=300
def detect(y,z):
    b=(y*z).mean(1); e=y-b[:,None]*z
    se=e.std(axis=1,ddof=1)/np.sqrt(N)
    return b,np.mean(abs(b/se)>t.ppf(.975,N-1))
def bridge():
    out=[]
    # q is randomized target sign; a hidden domain is hypothetical.
    # 'shield' is idealized ordinary optical leakage suppression. No actual shield built.
    for g,l in [(0,0),(.2,0),(0,.2),(.2,.2),(.05,0)]:
        q=np.broadcast_to(np.r_[np.ones(N//2),-np.ones(N//2)],(R,N))
        for mode in ['open','block_classical','sham']:
            g_eff=g if mode!='sham' else 0
            # In sham, ordinary target-correlated experimental leakage can still occur.
            l_eff=l if mode!='block_classical' else 0
            y=(g_eff+l_eff)*q+rng.normal(size=(R,N))
            b,reject=detect(y,q)
            out.append({'g_hypothetical':g,'leak':l,'control':mode,'mean_effect':float(b.mean()),'rejection_rate':float(reject),'R':R,'n':N})
    return out
def budget():
    # Dimensionless power units. Pin=100; Pout=100+true additional input.
    # Independent channel noise scale 4. Constant output detector bias 2.
    # A reference measurement with known equal input/output measures that bias.
    out=[]
    n=64
    for extra,bias in [(0,0),(0,2),(2,0),(2,2),(0,2)]:
      drift=2 if (extra,bias)==(0,2) and len(out)==4 else 0
      actual=extra+bias+drift+rng.normal(0,4*np.sqrt(2),(R,n)).mean(1)
      cal=bias+rng.normal(0,4*np.sqrt(2),(R,n)).mean(1)
      # Known noise in synthetic design; independent calibration uncertainty propagated.
      naive_se=4*np.sqrt(2/n); cal_se=4*np.sqrt(4/n)
      out.append({'additional_power':extra,'detector_bias':bias,'unmodeled_drift':drift,'naive_mean_residual':float(actual.mean()),'corrected_mean_residual':float((actual-cal).mean()),'naive_positive_rate':float((actual>1.96*naive_se).mean()),'corrected_positive_rate':float(((actual-cal)>1.96*cal_se).mean()),'R':R,'n_per_measurement':n})
    return out
def adaptation():
    # Synthetic nonstationary two-choice environment: best action switches halfway.
    # Higher reward is by design objective; no consciousness is modeled.
    n=R; steps=120; rows=[]
    for mode in ['fixed_instinct','random','learning','nonadaptive_memory']:
        Q=np.full((n,2),.5); rewards=[]; best_choices=[]
        for k in range(steps):
            best=0 if k<steps//2 else 1
            if mode=='fixed_instinct': a=np.zeros(n,int)
            elif mode=='random': a=rng.integers(0,2,n)
            else:
                greedy=np.argmax(Q+rng.random(Q.shape)*1e-10,axis=1)
                a=np.where(rng.random(n)<.10,rng.integers(0,2,n),greedy)
            r=(rng.random(n)<np.where(a==best,.8,.2)).astype(float)
            if mode=='learning' or (mode=='nonadaptive_memory' and k<60):
                Q[np.arange(n),a]+=.20*(r-Q[np.arange(n),a])
            rewards.append(r);best_choices.append(a==best)
        r=np.array(rewards); b=np.array(best_choices)
        rows.append({'policy':mode,'n_agents':n,'reward_before_change':float(r[:60].mean()),'reward_after_change':float(r[60:].mean()),'optimal_actions_last_20':float(b[-20:].mean())})
    return rows
if __name__=='__main__':
 print(json.dumps({'seed':2026121702,'bridge':bridge(),'energy_accounting':budget(),'adaptation':adaptation()},indent=2))
