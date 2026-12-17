"""Regression checks for synthetic MFC v0.1. Not empirical validation."""
import json,sys,math
d=json.load(open(sys.argv[1]))
a=d['energy'];assert math.isclose(a['mass_energy_J'],.1*299792458**2)
assert a['force_to_weight']<1e-20
rows=d['optical_channel'];assert len(rows)==24
assert sum(r['n'] for r in rows)==2400000
assert all(abs(r['accuracy']-.25)<.01 for r in rows if r['modulation']==0)
def row(dark,mod,T=1):return next(r for r in rows if r['dark_counts_s']==dark and r['modulation']==mod and r['bin_s']==T)
assert row(1,.1)['accuracy']>.95 and row(1000,.1)['accuracy']<.60
assert row(1000,.1,10)['accuracy']>row(1000,.1)['accuracy']
m=d['habit_attractor'];assert m[2]['retained_fraction_x_gt_.2']==0 and m[3]['retained_fraction_x_gt_.2']>.95
assert m[6]['retained_fraction_x_gt_.2']==0 and m[7]['retained_fraction_x_gt_.2']==0
assert m[8]['retained_fraction_x_gt_.2']>.95
w=d['wavefront'];assert w['exact_complex_reconstruction_corr']>.999999
assert w['shifted_intensity_max_relative_error']<1e-12 and w['shifted_image_corr']<.5
f=d['fractal'];assert abs(f['fractal_fitted_dimension']-f['expected_dimension'])<1e-10
assert abs(f['shuffled_mean_dimension']-f['fractal_fitted_dimension'])<.1
assert all(p['exact_alpha']<=.005 and p['power']>=.9 for p in d['power'])
assert d['consciousness_identifiability']['log_Bayes_factor']==0
print('16 regression assertions passed')
