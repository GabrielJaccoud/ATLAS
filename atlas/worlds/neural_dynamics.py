"""NEXUS NeuroLab 0.2: illustrative multiscale neural and optical dynamics.

No biological experiments, actual organoids, clinical inference, sentience,
quantum neural coupling or external actions. All mappings are uncalibrated.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, replace
import json
import math
from pathlib import Path

VERSION = "0.2.0"
BRAIN = (
    "thalamus", "sensory_cortex", "association_cortex", "prefrontal_cortex",
    "hippocampus", "amygdala", "brainstem", "cerebellum", "basal_ganglia",
)
# Directional illustrative graph, not atlas/DTI connectivity data.
BRAIN_LINKS = (
    (0, 1, .9), (1, 0, .6), (1, 2, .8), (2, 1, .5), (2, 3, .8),
    (3, 2, .7), (2, 4, .5), (4, 2, .6), (4, 5, .45), (5, 4, .5),
    (5, 3, .5), (3, 5, .35), (6, 0, .4), (6, 3, .35), (6, 5, .3),
    (0, 7, .45), (7, 0, .4), (2, 8, .4), (8, 0, .6), (3, 8, .5),
)
BANDS = ((350, 500, .15, 1.6, .20), (500, 650, .35, 1.0, .35),
         (650, 900, .35, .5, .40), (900, 1300, .15, .8, .15))
LIMITS = (
    "Normalized synthetic activity and hormone proxies; no human/organoid calibration.",
    "Organoid and brain architectures are distinct reduced models, not physical tissue.",
    "Optical feedback is an optional assumption, not evidence of neural photon communication.",
    "No consciousness, interdimensionality, or cosmic communication measurement.",
)

@dataclass(frozen=True)
class Config:
    architecture: str = "ring"
    organoids: int = 4
    coupling: float = .8
    inhibition: float = 1.0
    plasticity: float = 0.0
    optical_gain: float = 0.0
    optical_block: bool = False
    shared_drive: float = .15
    noise: float = .02
    hour: float = 2.0
    night_light: float = 0.0
    stress: float = .2
    pulse: float = .9
    source_rate: float = 80.0
    optical_depth: float = 1.0
    background_rate: float = 5.0
    dark_rate: float = 2.0
    exposure: float = 1.0
    duration: float = 5.0
    dt: float = .01
    seed: int = 92731

    def validate(self) -> None:
        if self.architecture not in ("isolated", "ring", "brain"):
            raise ValueError("Unknown architecture")
        if type(self.organoids) is not int or not 1 <= self.organoids <= 8:
            raise ValueError("Use 1–8 virtual organoid nodes")
        if type(self.seed) is not int or not 0 <= self.seed <= 4294967295:
            raise ValueError("Seed must be an unsigned 32-bit integer")
        if type(self.optical_block) is not bool:
            raise ValueError("optical_block must be boolean")
        bounds = {
            "coupling": (0, 2), "inhibition": (.2, 2), "plasticity": (0, .5),
            "optical_gain": (0, .5), "shared_drive": (0, .6), "noise": (0, .20),
            "hour": (0, 23.99), "night_light": (0, 1), "stress": (0, 1),
            "pulse": (0, 2), "source_rate": (0, 10000), "optical_depth": (0, 10),
            "background_rate": (0, 1000), "dark_rate": (0, 1000), "exposure": (.1, 60),
            "duration": (3, 12), "dt": (.005, .02),
        }
        for k, (lo, hi) in bounds.items():
            v = getattr(self, k)
            if type(v) not in (int, float) or not math.isfinite(v) or not lo <= v <= hi:
                raise ValueError(f"Invalid {k}")

def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, x))

def sigmoid(x: float) -> float:
    return 1 / (1 + math.exp(-clamp(x, -60, 60)))

def relax(x: float, target: float, dt: float, tau: float) -> float:
    # Convex exponential relaxation towards frozen target; bounded by construction.
    return x + (target - x) * (-math.expm1(-dt/tau))

class RNG:
    def __init__(self, seed: int):
        self.state = seed
    def next(self) -> float:
        self.state = (1664525*self.state + 1013904223) & 0xffffffff
        return self.state / 4294967296

def endocrine_profile(c: Config) -> list[dict]:
    """Separate hours clock, 48 h burn-in. Daily phase imposed, not predicted entrainment."""
    c.validate()
    dt = .05
    scn = sympathetic = mel = crh = acth = cortisol = pressure = .25
    out = []
    for k in range(1440):  # 72 hours at 0.05 h; report the last day.
        hour = (k % 480)*dt
        day = 1.0 if 7 <= hour < 19 else 0.0
        light = max(day, c.night_light if 0 <= hour < 4 else 0.0)
        night = .5+.5*math.cos(2*math.pi*(hour-3)/24)
        # Circadian SCN day proxy with immediate retinal light masking.
        scn = relax(scn, clamp((1-night)*.85+light*.15), dt, .25)
        # Abstract PVN/spinal/superior cervical ganglion sympathetic route.
        sympathetic = relax(sympathetic, clamp((1-scn)*(1-light)*night), dt, .25)
        mel = relax(mel, sympathetic, dt, .6)
        morning = .5+.5*math.cos(2*math.pi*(hour-8)/24)
        crh = relax(crh, clamp((.12+.28*morning+.55*c.stress)/(1+1.4*cortisol)), dt, .3)
        acth = relax(acth, clamp(1.3*crh/(1+.6*cortisol)), dt, .2)
        cortisol = relax(cortisol, clamp(1.35*acth), dt, .8)
        scheduled_wake = day > 0  # Exogenous schedule, not inferred sleep.
        pressure = relax(pressure, 1.0 if scheduled_wake else 0.0, dt, 12 if scheduled_wake else 4)
        arousal = clamp(.35+.33*day+.2*cortisol-.23*mel-.16*pressure)
        if k >= 960:
            out.append(dict(hour=hour, light=light, scn=scn, sympathetic=sympathetic,
                            melatonin=mel, crh=crh, acth=acth, cortisol=cortisol,
                            sleep_pressure=pressure, arousal=arousal))
    return out

def topology(c: Config) -> tuple[list[str], list[list[float]], list[list[float]]]:
    labels = list(BRAIN) if c.architecture == "brain" else [f"organoid_{i+1}" for i in range(c.organoids)]
    n = len(labels)
    w = [[0.0]*n for _ in range(n)]  # w[target][source]
    optical = [[0.0]*n for _ in range(n)]
    if c.architecture == "brain":
        for a,b,v in BRAIN_LINKS:
            w[b][a] = v
        # Hypothetical local optical links only; no long-distance/cosmic transfer.
        for a,b in ((1,2),(2,3),(4,5)):
            optical[b][a] = optical[a][b] = 1.0
    else:
        for a in range(n):
            if n > 1:
                for b in {(a+1)%n,(a-1)%n}:
                    optical[b][a] = 1.0  # neighboring compartments, not actual tissue geometry
                    if c.architecture == "ring":
                        w[b][a] = 1.0
    for mat in (w,optical):
        for i,row in enumerate(mat):
            total = sum(row)
            if total > 1:
                mat[i] = [v/total for v in row]
    return labels,w,optical

def average(x: list[float]) -> float:
    return sum(x)/len(x) if x else 0.0

def correlation(a: list[float], b: list[float]) -> float | None:
    aa,bb = average(a),average(b)
    s1 = sum((x-aa)**2 for x in a)
    s2 = sum((y-bb)**2 for y in b)
    if s1*s2 < 1e-24:
        return None
    return clamp(sum((x-aa)*(y-bb) for x,y in zip(a,b,strict=True))/math.sqrt(s1*s2),-1,1)

def optics(redox: float, c: Config, nodes: int) -> dict:
    """Explicit spectral assumptions, photon count expectation, no biological calibration."""
    bands = []
    total_e = total_d = 0.0
    for low_nm,high_nm,weight,tau,qe in BANDS:
        emitted = nodes*c.source_rate*redox*weight*c.exposure
        transmission = math.exp(-tau*c.optical_depth)
        detected = emitted*transmission*qe
        total_e += emitted
        total_d += detected
        bands.append(dict(low_nm=low_nm,high_nm=high_nm,emitted_expected=emitted,transmission=transmission,
                          efficiency=qe,detected_expected=detected))
    background = (c.background_rate+c.dark_rate)*c.exposure
    count = total_d+background
    return dict(bands=bands, emitted_expected=total_e, detected_signal_expected=total_d,
                background_expected=background, total_expected=count,
                shot_noise_sd=math.sqrt(count), signal_to_shot_noise=total_d/math.sqrt(count) if count else 0.0,
                exposure_s=c.exposure, calibration="synthetic_parameters",
                window="350–1300 nm illustrative spectrum")

def neural(c: Config, endocrine: dict, stimulate: bool) -> dict:
    labels,w,opt = topology(c)
    n = len(labels)
    rng = RNG(c.seed)
    e = [.13+.04*rng.next() for _ in labels]
    i = [.10+.03*rng.next() for _ in labels]
    a = [.08]*n
    r = [.18]*n
    base = [row[:] for row in w]
    series = []
    n_steps = math.floor(c.duration/c.dt+.5)
    factor = 0.0 if c.optical_block else c.optical_gain
    # Spectral transmission weight used only by the hypothesized local optical channel.
    transfer = sum(weight*math.exp(-tau*c.optical_depth) for _,_,weight,tau,_ in BANDS)
    for step in range(n_steps):
        t = (step+.5)*c.dt
        shared = c.shared_drive*(.7*math.sin(2*math.pi*2*t)+.3*math.sin(2*math.pi*5*t))
        noise = [c.noise*(2*rng.next()-1) for _ in range(n)]
        endocrine_drive = .25*(endocrine["arousal"]-.4) if c.architecture=="brain" else 0.0

        def targets(es, ins, ads, rs, t=t, shared=shared, noise=noise, endocrine_drive=endocrine_drive):
            et, it, at, rt = [], [], [], []
            for j in range(n):
                network = c.coupling*sum(w[j][k]*es[k] for k in range(n))
                # Hypothetical local transfer per relative 80 photons/s.
                optical = factor*(c.source_rate/80)*transfer*sum(opt[j][k]*(rs[k]-.18) for k in range(n))
                pulse = c.pulse if stimulate and j == 0 and 1 <= t < 1.2 else 0.0
                drive = .32+shared+network+optical+pulse+noise[j]+endocrine_drive
                et.append(sigmoid(5*(2.4*es[j]-2.5*c.inhibition*ins[j]-1.5*ads[j]+drive-.55)))
                it.append(sigmoid(4*(2.3*es[j]-.8*ins[j]-.38)))
                at.append(es[j])
                rt.append(clamp(.08+.8*es[j]+.1*ins[j]))
            return et,it,at,rt

        state=(e,i,a,r)
        taus=(.045,.028,.32,.5)
        first=targets(*state)
        mid=tuple([relax(x,y,c.dt/2,tau) for x,y in zip(xs,ys,strict=True)]
                  for xs,ys,tau in zip(state,first,taus,strict=True))
        corrected=targets(*mid)
        e1,i1,a1,r1=tuple([relax(x,y,c.dt,tau) for x,y in zip(xs,ys,strict=True)]
                          for xs,ys,tau in zip(state,corrected,taus,strict=True))
        if c.plasticity > 0:
            # Toy correlation Hebbian update with decay and bounded existing edges only.
            for j in range(n):
                for k in range(n):
                    if base[j][k]>0:
                        w[j][k] = clamp(w[j][k]+c.dt*c.plasticity*((e[j]-.2)*(e[k]-.2)-.5*(w[j][k]-base[j][k])),0,2*base[j][k])
        e,i,a,r = e1,i1,a1,r1
        series.append(dict(t_s=(step+1)*c.dt,exc=e[:],inh=i[:],adapt=a[:],redox=r[:]))
    return dict(labels=labels,weights=w,series=series)

def bell_demo(a: float = 0.0, b: float = math.pi/4) -> dict:
    """Ideal singlet analytic joint distribution; no link to the neural model."""
    corr = -math.cos(a-b)
    joint = {f"{x},{y}": (1+x*y*corr)/4 for x in (-1,1) for y in (-1,1)}
    return dict(joint=joint,marginal_a_plus=sum(joint[f"1,{y}"] for y in (-1,1)),
                marginal_b_plus=sum(joint[f"{x},1"] for x in (-1,1)), correlation=corr,
                interpretation="Correlações sem canal de mensagem local; modelo de dois qubits ideal, não cerebral.")

def simulate(c: Config) -> dict:
    c.validate()
    profile = endocrine_profile(c)
    state = profile[min(479,math.floor(c.hour/.05+.5))]
    baseline = neural(c,state,False)
    trial = neural(c,state,True)
    paired = list(zip(baseline["series"],trial["series"],strict=True))
    after = [(a,b) for a,b in paired if b["t_s"]>1]
    n = len(trial["labels"])
    response = [average([abs(a["exc"][j]-b["exc"][j]) for a,b in after]) for j in range(n)]
    correlation_pairs = []
    for j in range(n):
        for k in range(j+1,n):
            val=correlation([x["exc"][j] for x in baseline["series"]],[x["exc"][k] for x in baseline["series"]])
            if val is not None:
                correlation_pairs.append(val)
    redox = average([average(x["redox"]) for x in trial["series"]])
    sample_stride=max(1,len(trial["series"])//250)
    sampled=[dict(t_s=b["t_s"],exc=b["exc"],inh=b["inh"],redox=b["redox"],
                  control_exc=a["exc"]) for a,b in paired[::sample_stride]]
    return dict(version=VERSION,stage="synthetic_simulation",config=asdict(c),labels=trial["labels"],
                final_weights=trial["weights"],neural=sampled,endocrine=profile[::4],selected_endocrine=state,
                metrics=dict(mean_exc=average([average(x["exc"]) for x in trial["series"]]),
                             mean_pair_correlation=average(correlation_pairs) if correlation_pairs else None,
                             perturbation_local=response[0],perturbation_remote=average(response[1:]),
                             response_by_node=response,mean_redox=redox),
                optics=optics(redox,c,n),quantum_control=bell_demo(),limits=list(LIMITS),
                consciousness_measure=None,operational_promotion=False)

def benchmark() -> dict:
    base=Config()
    cases={}
    for name,c in (
        ("isolated",replace(base,architecture="isolated",coupling=0)),
        ("ring_2",replace(base,organoids=2)),
        ("ring_3",replace(base,organoids=3)),
        ("ring_4",base),
        ("brain_day",replace(base,architecture="brain",hour=12)),
        ("brain_night",replace(base,architecture="brain",hour=2)),
        ("hypothetical_optical_only",replace(base,architecture="isolated",coupling=0,optical_gain=.4)),
        ("optical_block",replace(base,architecture="isolated",coupling=0,optical_gain=.4,optical_block=True)),
        ("night_light",replace(base,night_light=1)),
    ):
        r=simulate(c)
        cases[name]={"metrics":r["metrics"],"melatonin":r["selected_endocrine"]["melatonin"],
                     "detected_signal_expected":r["optics"]["detected_signal_expected"]}
    # Two labels for same latent input cannot distinguish ontology.
    common=simulate(replace(base,architecture="isolated",coupling=0,shared_drive=.45))
    latent=simulate(replace(base,architecture="isolated",coupling=0,shared_drive=.45))
    a=bell_demo(0,0)
    b=bell_demo(math.pi/2,0)
    convergence=[]
    for dt in (.02,.01,.005):
        q=simulate(replace(base,dt=dt,noise=0))
        convergence.append({"dt_s":dt,"remote":q["metrics"]["perturbation_remote"]})
    return dict(version=VERSION,stage="synthetic_benchmark",cases=cases,step_sensitivity=convergence,
                checks=dict(isolated_no_remote=cases["isolated"]["metrics"]["perturbation_remote"],
                            optical_block_remote=cases["optical_block"]["metrics"]["perturbation_remote"],
                            latent_relabel_identical=common["neural"]==latent["neural"],
                            shared_input_mean_pair_correlation=common["metrics"]["mean_pair_correlation"],
                            shared_input_remote_effect=common["metrics"]["perturbation_remote"],
                            bell_marginal_delta=abs(a["marginal_b_plus"]-b["marginal_b_plus"])),
                empirical_validation=False)

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config",type=Path)
    parser.add_argument("--benchmark",action="store_true")
    args=parser.parse_args()
    try:
        if args.config and args.config.stat().st_size>16384:
            raise ValueError("Config exceeds 16 KiB")
        config=Config(**json.loads(args.config.read_text(encoding="utf-8"))) if args.config else Config()
        print(json.dumps(benchmark() if args.benchmark else simulate(config),ensure_ascii=False,allow_nan=False,indent=2))
    except (OSError, TypeError, ValueError) as exc:
        parser.exit(2,f"Invalid configuration: {exc}\n")

if __name__=="__main__":
    main()
