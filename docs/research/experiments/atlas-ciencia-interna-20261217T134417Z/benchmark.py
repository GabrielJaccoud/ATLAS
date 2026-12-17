"""MFC v0.1: synthetic mechanism-discrimination and energy bounds.
No human/animal measurement. python mfc_benchmark.py > mfc_results.json
Seed fixed; SI constants exact h,c,e; electron mass energy 510998.95 eV.
"""
import json
import numpy as np
from scipy.stats import binom
from scipy.optimize import brentq
RNG=np.random.default_rng(20261217)
h=6.62607015e-34;c=299792458.;e=1.602176634e-19
def energy():
    lam=550e-9; ep=h*c/lam
    flux=3000.; A=100.; P=flux*A*ep
    m=.1; E=m*c*c
    return {'lambda_nm':550,'photon_J':ep,'photon_eV':ep/e,'flux_photons_cm2_s':flux,'assumed_area_cm2':A,'emitted_W':P,
        'one_hour_J':P*3600,'mass_equiv_one_hour_kg':P*3600/c**2,'cake_kg':m,'mass_energy_J':E,
        'time_years_all_UPE':E/P/(365.25*86400),'time_years_20W_all_conversion':E/20/(365.25*86400),
        'required_visible_photons_naive_energy_only':E/ep,'pair_threshold_each_eV_head_on':510998.95,'threshold_over_visible':510998.95/(ep/e),
        'max_reflective_force_N':2*P/c,'cake_weight_N':m*9.81,'force_to_weight':(2*P/c)/(m*9.81)}
def channel(n=100000):
    out=[]
    # Four time bins, equal total expected signal conditional on label.
    # 3000 ph/s/cm² * 100 cm² * 1e-3 collection * .25 efficiency = 75 ph/s.
    # Modulation m changes target bin by +3m and other bins -m.
    # Background 1 or 1000 counts/s are assumed scenarios, not measured on a device.
    for d in [1.,1000.]:
      for T in [1.,10.]:
       for m in [0.,.01,.03,.1,.3,1.]:
        labels=RNG.integers(0,4,n)
        rates=np.full((n,4),(d+75*(1-m))*T)
        rates[np.arange(n),labels]=(d+75*(1+3*m))*T
        obs=RNG.poisson(rates)
        # randomized tie-breaking
        pred=np.argmax(obs+RNG.uniform(0,.4999,obs.shape),axis=1)
        corr=(labels==pred)
        J=np.zeros((4,4),float);np.add.at(J,(labels,pred),1);J/=n
        product=J.sum(1,keepdims=True)*J.sum(0,keepdims=True);mask=J>0
        mi=float(np.sum(J[mask]*np.log2(J[mask]/product[mask])))
        out.append({'dark_counts_s':d,'bin_s':T,'trial_s':4*T,'modulation':m,'accuracy':float(corr.mean()),'mi_bits_per_trial_plugin':mi,'decoded_bits_per_s':mi/(4*T),'n':n})
    return out
def memory():
    # Toy positive feedback x'= -x+tanh(w*x+u). w grows only while training pulses are supplied.
    # Repeated exposure could increase effective feedback, not generate a mind.
    def run(pulses,mode,perturb=False):
        n=3000; x=np.zeros(n); w=.6;dt=.05
        for k in range(pulses):
            for j in range(20):
                x+=dt*(-x+np.tanh(w*x+.8))+.025*np.sqrt(dt)*RNG.normal(size=n)
            if mode!='no_learning':w=min(1.6,w+.15)
            for j in range(10):
                x+=dt*(-x+np.tanh(w*x))+.025*np.sqrt(dt)*RNG.normal(size=n)
        trained=w
        if mode=='ablate':w=0.
        for j in range(800):
            if perturb and j==200:x-=.35
            x+=dt*(-x+np.tanh(w*x))+.025*np.sqrt(dt)*RNG.normal(size=n)
        return {'pulses':pulses,'mode':mode,'perturbation':perturb,'trained_w':trained,'post_w':w,'after_40_time_units_mean':float(x.mean()),'retained_fraction_x_gt_.2':float((x>.2).mean()),'n':n}
    return [run(p,m,q) for p,m,q in [(0,'learning',False),(1,'learning',False),(2,'learning',False),(3,'learning',False),(4,'learning',False),(7,'learning',False),(7,'no_learning',False),(7,'ablate',False),(7,'learning',True)]]
def wavefront():
    # Synthetic asymmetric "cake" icon; complex Fourier amplitude not physically measured.
    n=96;y,x=np.mgrid[:n,:n]
    obj=np.zeros((n,n))
    obj[(x>=20)&(x<76)&(y>=40)&(y<77)]=.6
    obj[(x>=20)&(x<76)&(y>=48)&(y<53)]=1.
    obj[(x-41)**2+(y-34)**2<7**2]=1.
    obj[(x-59)**2+(y-29)**2<5**2]=.8
    F=np.fft.fft2(obj,norm='ortho');mag=abs(F);energy0=np.sum(mag**2)
    shifted=np.roll(np.roll(obj,17,0),23,1); G=np.fft.fft2(shifted,norm='ortho')
    # Random real noise phase has Hermitian symmetry (allows real reconstruction).
    def corr(a,b):return float(np.corrcoef(a.ravel(),b.ravel())[0,1])
    cs=[]; es=[]
    for i in range(500):
     phase=np.angle(np.fft.fft2(RNG.normal(size=obj.shape),norm='ortho'))
     reconstructed=np.fft.ifft2(mag*np.exp(1j*phase),norm='ortho').real
     cs.append(corr(obj,reconstructed));es.append(abs(np.sum(reconstructed**2)/energy0-1))
    exact=np.fft.ifft2(F,norm='ortho').real
    return {'exact_complex_reconstruction_corr':corr(obj,exact),'shifted_image_corr':corr(obj,shifted),'shifted_intensity_max_relative_error':float(np.max(abs(abs(F)**2-abs(G)**2))/np.max(abs(F)**2)),'phase_scrambled_mean_corr':float(np.mean(cs)),'phase_scrambled_95pct_corr':float(np.quantile(cs,.95)),'energy_max_fractional_error':float(max(es)),'n_surrogates':len(cs)}
def fractal():
    # Sierpinski carpet with true scale factor 3, 8 retained of 9 boxes.
    x=np.ones((1,1),bool); base=np.ones((3,3),bool);base[1,1]=False
    for _ in range(5):x=np.kron(x,base)
    N=x.shape[0]; scales=3**np.arange(6)
    def fit(a):
       n=np.array([a.reshape(N//s,s,N//s,s).any((1,3)).sum() for s in scales])
       return float(np.polyfit(np.log(N/scales),np.log(n),1)[0]),n.tolist()
    d,counts=fit(x);ds=[]
    for i in range(500):
     q=RNG.permutation(x.ravel()).reshape(x.shape);ds.append(fit(q)[0])
    return {'side_pixels':N,'occupied_pixels':int(x.sum()),'expected_dimension':float(np.log(8)/np.log(3)),'fractal_fitted_dimension':d,'fractal_box_counts':counts,'shuffled_mean_dimension':float(np.mean(ds)),'shuffled_sd':float(np.std(ds)),'note':'Finite-scale slope is not proof of true fractality or consciousness.'}
def power():
    out=[]
    for p in [.30,.35,.40]:
        for n in range(1,3001):
            k=int(binom.isf(.005,n,.25))+1
            if k<=n and binom.sf(k-1,n,p)>=.9:
                out.append({'p_H1':p,'n_independent_trials':n,'critical_correct':k,'exact_alpha':float(binom.sf(k-1,n,.25)),'power':float(binom.sf(k-1,n,p))});break
    return out
def consciousness():
    # Two descriptions with identical observable likelihood p(y|brain).
    # Extra latent property is unobservable unless it modifies a testable prediction.
    n=10000; y=RNG.normal(size=n)
    ell=-.5*(y*y+np.log(2*np.pi))
    return {'n':n,'log_likelihood_H0':float(ell.sum()),'log_likelihood_H1_same_observables':float(ell.sum()),'log_Bayes_factor':0.,'posterior_prior_examples':[{'prior':p,'posterior':p} for p in [.01,.1,.5,.9]]}
if __name__=='__main__':
 print(json.dumps({'seed':20261217,'energy':energy(),'optical_channel':channel(),'habit_attractor':memory(),'wavefront':wavefront(),'fractal':fractal(),'power':power(),'consciousness_identifiability':consciousness()},indent=2,allow_nan=False))
