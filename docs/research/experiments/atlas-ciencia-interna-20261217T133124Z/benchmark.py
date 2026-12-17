"""ATLAS experimental benchmark v1; offline/research-only; Python 3, numpy scipy sklearn.
Run: python atlas_experiments.py 'EEG Eye State.arff' > results.json
EEG source https://doi.org/10.24432/C57G7J (download archive from UCI).
Numerical reference data: Cancers 2020 doi:10.3390/cancers12041001 tables 1–2;
NBS SP250-17 table 1 (https://www.nist.gov/system/files/documents/calibrations/sp250-17.pdf).
"""
import sys,json,hashlib
import numpy as np
from scipy.stats import t as tdist, rankdata
from scipy.interpolate import PchipInterpolator
from scipy.signal import periodogram
from scipy.io import arff
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score, roc_auc_score
R,N=3000,500
rng=np.random.default_rng(20261217)
def centered(x): return x-x.mean(axis=1,keepdims=True)
def residual(x,u):
    return x-u*((x*u).sum(1)/(u*u).sum(1))[:,None]
def estimate(x,y,z=None):
    z=x if z is None else z
    den=(z*x).sum(1)
    b=(z*y).sum(1)/den
    e=y-b[:,None]*x
    se=np.sqrt((z*z*e*e).sum(1))/abs(den)*np.sqrt(N/(N-3))
    return b,se
def metrics(b,s,beta):
    return dict(mean=float(np.mean(b)),bias=float(np.mean(b-beta)),rmse=float(np.sqrt(np.mean((b-beta)**2))),reject_zero=float(np.mean(abs(b)>1.96*s)),coverage=float(np.mean(abs(b-beta)<=1.96*s)))
def causal():
    out={}
    for beta,pi,gamma in [(0,.8,0),(.2,.8,0),(0,.8,.2),(0,.05,0),(.2,.05,0)]:
        u,z,ex,ey,ep=[centered(rng.normal(size=(R,N))) for _ in range(5)]
        x=u+pi*z+ex; y=beta*x+u+gamma*z+ey; proxy=u+ep
        models={'naive':estimate(x,y),'oracle':estimate(residual(x,u),residual(y,u)),'proxy':estimate(residual(x,proxy),residual(y,proxy)),'IV':estimate(x,y,z)}
        first,fse=estimate(z,x)
        # Anderson-Rubin test H0: beta=0 uses reduced form with robust SE.
        ar,arse=estimate(z,y)
        out[f'beta={beta},pi={pi},direct={gamma}']={**{k:metrics(*v,beta) for k,v in models.items()},'median_first_stage_F':float(np.median((first/fse)**2)),'AR_reject_zero':float(np.mean(abs(ar)>1.96*arse))}
    return out
def error():
    out={}
    for beta,sigma,rho in [(.5,0,0),(.5,.5,0),(.5,1,0),(.5,2,0),(.5,1,.5),(0,1,0)]:
        x,e,a,b=[centered(rng.normal(size=(R,N))) for _ in range(4)]
        y=beta*x+e; w=x+sigma*a; v=x+sigma*(rho*a+np.sqrt(1-rho*rho)*b)
        out[f'beta={beta},sigma={sigma},rho={rho}']={'OLS':metrics(*estimate(w,y),beta),'replicate_IV':metrics(*estimate(w,y,v),beta),'theoretical_OLS':beta/(1+sigma*sigma),'theoretical_replicate':beta/(1+rho*sigma*sigma)}
    return out
def upe():
    # Only transcribed published numerical aggregates; cell lines are descriptive units.
    # No individual counts or sample sizes available for these tables.
    pmt1=np.array([[2631,828],[2518,382],[3070,662],[3138,6897],[3240,943],[2927,1095],[2696,786]])
    pmt2=np.array([[79,25],[81,49.5],[80,56],[139,169],[76,32],[229,175],[62,31],[11,71],[116,83],[128,119],[120,90]])
    out={}
    for name,m in [('PMT1',pmt1),('PMT2',pmt2)]:
        a,b=m[:3,0],m[3:,0]; auc=np.mean(b[:,None]>a)+.5*np.mean(b[:,None]==a)
        # direct classification on published line means only: threshold learned leaving one line out
        pred=[]
        for i in range(len(m)):
            mask=np.arange(len(m))!=i; label=np.arange(len(m))>=3
            cut=(np.mean(m[mask&~label,0])+np.mean(m[mask&label,0]))/2
            pred.append(m[i,0]>cut)
        out[name]=dict(reference_mean=float(a.mean()),cancer_mean=float(b.mean()),relative_delta=float(b.mean()/a.mean()-1),line_mean_auc=float(auc),loo_balanced_accuracy=float(balanced_accuracy_score(label,pred)),line_n=len(m),median_sd_over_mean=float(np.median(m[:,1]/m[:,0])))
    return out
def eeg(path):
    raw=open(path,'rb').read(); data,_=arff.loadarff(path)
    x=np.column_stack([data[n] for n in data.dtype.names[:-1]])
    y=data[data.dtype.names[-1]].astype(int)
    # Fixed non-overlapping 2-s windows; reject extreme device artefacts (fixed 100–10000 raw-unit bound).
    # For retained windows: label majority; no leakage from test to scaler/model.
    feats=[]; ys=[]; ids=[]; discarded=0
    for i in range(0,len(y)-255,256):
        w=x[i:i+256]
        if not np.isfinite(w).all() or np.any((w<100)|(w>10000)):
            discarded+=1; continue
        f,p=periodogram(w,fs=128,axis=0,detrend='linear')
        band=np.stack([p[(f>=lo)&(f<hi)].sum(0) for lo,hi in [(1,4),(4,8),(8,13),(13,30),(30,45)]])
        prob=(p[(f>=1)&(f<=45)]+1e-12); prob/=prob.sum(0)
        ent=-(prob*np.log(prob)).sum(0)/np.log(len(prob))
        cor=np.nan_to_num(np.corrcoef(w,rowvar=False)); eig=np.maximum(np.linalg.eigvalsh(cor),1e-12); eig/=eig.sum()
        integ=-np.sum(eig*np.log(eig))/np.log(len(eig))
        feats.append((np.r_[w.mean(0),np.log(w.std(0)+1e-6)],np.log(band.ravel()+1e-8),np.r_[ent,cor[np.triu_indices(14,1)],integ]))
        ys.append(int(np.mean(y[i:i+256])>=.5)); ids.append(i//256)
    a,b,c=map(np.array,zip(*feats)); ys=np.array(ys); ids=np.array(ids)
    out={'raw_n':len(y),'raw_closed_fraction':float(y.mean()),'sha256':hashlib.sha256(raw).hexdigest(),'usable_windows':len(ys),'discarded_windows':discarded,'class_counts':np.bincount(ys).tolist(),'folds':[],'features':{}}
    # Chronological five blocks based on original window index; one-window temporal guard.
    folds=np.array_split(np.arange(len(y)//256),5)
    for block in folds:
        te=np.isin(ids,block); tr=(ids<block[0]-1)|(ids>block[-1]+1)
        out['folds'].append({'train_n':int(tr.sum()),'test_n':int(te.sum()),'test_classes':np.bincount(ys[te],minlength=2).tolist()})
    for name,M in [('amplitude',a),('spectral',b),('entropy_network',c),('combined',np.column_stack((a,b,c)))]:
        pred=np.zeros(len(ys)); hard=np.zeros(len(ys)); fold_scores=[]
        for block in folds:
            te=np.isin(ids,block); tr=(ids<block[0]-1)|(ids>block[-1]+1)
            model=make_pipeline(StandardScaler(),LogisticRegression(C=.1,max_iter=3000))
            model.fit(M[tr],ys[tr]); pred[te]=model.predict_proba(M[te])[:,1]; hard[te]=model.predict(M[te])
            fold_scores.append(float(balanced_accuracy_score(ys[te],hard[te])) if len(np.unique(ys[te]))==2 else None)
        # strictly forward external temporal holdout: last ~40% windows; train on first ~60% with guard
        cutoff=35; tr=ids<cutoff-1; te=ids>=cutoff
        model=make_pipeline(StandardScaler(),LogisticRegression(C=.1,max_iter=3000)).fit(M[tr],ys[tr])
        out['features'][name]=dict(blocked_BA=float(balanced_accuracy_score(ys,hard)),blocked_AUC=float(roc_auc_score(ys,pred)),fold_BA=fold_scores,forward_BA=float(balanced_accuracy_score(ys[te],model.predict(M[te]))),forward_AUC=float(roc_auc_score(ys[te],model.predict_proba(M[te])[:,1])))
    out['forward_test_classes']=np.bincount(ys[ids>=35],minlength=2).tolist()
    return out
def optical():
    # NBS SP250-17 Table 1 regular grid 250–960 nm only, historic typical detector.
    y=np.array([.115,.109,.097,.091,.093,.098,.100,.100,.102,.101,.098,.095,.102,.117,.132,.148,.162,.177,.192,.207,.222,.237,.251,.266,.281,.2940,.3077,.3223,.3364,.3504,.3632,.3762,.3886,.4011,.4126,.4246,.4353,.4457,.4562,.4660,.4756,.4850,.4940,.5024,.5113,.5196,.5275,.5352,.5429,.5503,.5572,.5641,.5708,.5773,.5838,.5903,.597,.602,.608,.614,.620,.625,.630,.636,.641,.646,.651,.656,.659,.661,.661,.656])
    w=np.arange(250,961,10); assert len(y)==len(w)
    # Hold out alternating interior wavelengths; keep both endpoints.
    test=np.arange(len(w))%2==1; test[-1]=False; train=~test
    tol=np.select([w<400,w<500,w<=850],[.06,.019,.008],default=.022)
    preds={'linear':np.interp(w[test],w[train],y[train]),'PCHIP':PchipInterpolator(w[train],y[train])(w[test]),'constant_550':np.full(test.sum(),y[w==550][0])}
    out={'train_n':int(train.sum()),'test_n':int(test.sum()),'models':{}}
    for k,v in preds.items():
        err=abs(v/y[test]-1); out['models'][k]={'mean_abs_relative_error':float(err.mean()),'max_abs_relative_error':float(err.max()),'within_historical_table2_bounds':float(np.mean(err<=tol[test]))}
    return out
if __name__=='__main__':
    print(json.dumps({'seed':20261217,'repetitions_per_case':R,'n_per_case':N,'causality':causal(),'measurement_error':error(),'UPE':upe(),'EEG':eeg(sys.argv[1]),'optical':optical()},indent=2,allow_nan=False))
