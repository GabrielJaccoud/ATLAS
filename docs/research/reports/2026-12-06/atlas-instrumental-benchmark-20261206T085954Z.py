"""Replay NIST Pontius physical measurements with ATLAS v1. No new acquisition."""
import json
import math
import numpy as np
from atlas.research.science_library import instrument_calibration

# Source: https://itl.nist.gov/div898/handbook/pmd/section6/pmd611.htm
# Two increasing ramps, independently held out second ramp; not random order.
x = np.arange(1, 21, dtype=float)*150000
a = np.array([.11019,.21956,.32949,.43899,.54803,.65694,.76562,.87487,.98292,1.09146,1.20001,1.30822,1.41599,1.52399,1.63194,1.73947,1.84646,1.95392,2.06128,2.16844])
b = np.array([.11052,.22018,.32939,.43886,.54798,.65739,.76596,.87474,.98300,1.09150,1.20004,1.30818,1.41613,1.52408,1.63159,1.73965,1.84696,1.95445,2.06177,2.16829])
span=x[-1]-x[0]
tol=.001*span # illustrative engineering gate, not a NIST specification
def score(est):
    e=np.array(est)-x
    return {'rmse_load_units':float(np.sqrt(np.mean(e**2))),'max_abs_load_units':float(np.max(abs(e))), 'bias_load_units':float(np.mean(e)), 'rmse_percent_span':float(100*np.sqrt(np.mean(e**2))/span),'max_abs_percent_span':float(100*np.max(abs(e))/span),'within_tolerance':int(sum(abs(e)<=tol)), 'n':len(e)}
lin=[instrument_calibration(float(x[0]),float(x[-1]),float(a[0]),float(a[-1]),float(y)) for y in b]
# Fit alternatives on same training ramp; scaled load prevents ill-conditioned regression.
t=x/1e6
p1=np.polynomial.polynomial.polyfit(t,a,1)
p2=np.polynomial.polynomial.polyfit(t,a,2)
def inverse_quadratic(y):
    c0,c1,c2=p2
    # stable root near physical interval; no clipping of extrapolated readings
    roots=np.polynomial.polynomial.polyroots([c0-y,c1,c2])
    real=[float(z.real) for z in roots if abs(z.imag)<1e-10]
    return min(real,key=lambda v:abs(v-1.575))*1e6
qa=[inverse_quadratic(y) for y in b]
ols=[(y-p1[0])/p1[1]*1e6 for y in b]
# verify transcription/fit against NIST certified values on full dataset, not holdout.
coefs=np.polynomial.polynomial.polyfit(np.tile(t,2),np.r_[a,b],2)/np.array([1,1e6,1e12])
cert=np.array([.673565789473684e-3,.732059160401003e-6,-.316081871345029e-14])
result={'evidence_stage':'historical_physical_data_replay','source':'https://itl.nist.gov/div898/handbook/pmd/section6/pmd611.htm','software_commit':'084c06a6c0dc3f51c728b12abf29cc2d60a000a7','train_n':20,'holdout_n':20,'span_load_units':float(span),'illustrative_tolerance_load_units':float(tol),'two_point_atlas':score([r['estimate'] for r in lin]),'extrapolations':sum(r['extrapolation'] for r in lin),'linear_ols':score(ols),'quadratic_ols':score(qa),'full_data_certified_coefficients_match':bool(np.allclose(coefs,cert,rtol=1e-7,atol=0)), 'reproduced_coefficients':coefs.tolist(),'certified_coefficients':cert.tolist(),'limits':['Historical measurements, no new sensor measurements or calibration certification','Sequential ramps confound drift and nonlinearity','Tolerance is illustrative, not NIST specification','One instrument dataset, no generalization to other sensors or psi hypotheses']}
print(json.dumps(result,indent=2))
