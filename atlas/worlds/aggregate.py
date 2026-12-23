"""NEXUS Aggregate 0.4: configurable latent, layered architecture and optical controls.

The labels are historical/conceptual categories, not measured nonphysical bodies.
All latent channels are virtual. No subjective-experience or clinical inference.
"""
from __future__ import annotations

import argparse
import json
import math
import random
from dataclasses import asdict, dataclass, replace
from functools import lru_cache
from pathlib import Path
from statistics import mean

from atlas.worlds.neural_dynamics import clamp, relax
from atlas.worlds.organism import Organism, Scenario

VERSION = "0.4.0"
PRINCIPLES = (
    ("rupa", "Rupa / Sthula Sharira", "forma corporal"),
    ("prana", "Prana", "principio vital"),
    ("linga", "Linga Sharira", "forma astral / duplo"),
    ("kama", "Kama Rupa", "desejo e impulsos"),
    ("manas", "Manas", "mente"),
    ("buddhi", "Buddhi", "alma espiritual"),
    ("atma", "Atma", "principio espiritual"),
)
APOMETRIA = ("Corpo físico", "Duplo etérico", "Corpo astral", "Mental inferior",
             "Mental superior", "Corpo búdico", "Corpo átmico")
LIMITS = {
    "medium": "synthetic_only_except_labelled_published_aggregates",
    "latent_states_are_physical_dimensions": False,
    "subjective_experience_measure": None,
    "external_validation": False,
    "operational_promotion": False,
}


@dataclass(frozen=True)
class AggregateConfig:
    seed: int = 70419
    bodies: int = 7
    levels: int = 7
    sublevels: int = 7
    topology: str = "layered"
    taxonomy: str = "apometria"
    coupling: float = .85
    feedforward: float = .6
    feedback: float = 0.0
    pineal_bridge: float = 0.0
    optical_bridge: float = 0.0
    duration: float = 6.0
    dt: float = .05

    def validate(self):
        if type(self.seed) is not int or not 0 <= self.seed < 2**32:
            raise ValueError("Invalid seed")
        if any(type(x) is not int or not 3 <= x <= 9 for x in (self.bodies, self.levels, self.sublevels)):
            raise ValueError("Each axis must have 3–9 units")
        if self.topology not in ("layered", "flat", "relabelled"):
            raise ValueError("Unknown topology")
        if self.taxonomy not in ("apometria", "blavatsky", "neutral"):
            raise ValueError("Unknown taxonomy")
        ranges = dict(duration=(3, 15), dt=(.025, .1))
        for k, value in asdict(self).items():
            if k in ("seed", "bodies", "levels", "sublevels", "topology", "taxonomy"):
                continue
            lo, hi = ranges.get(k, (0, 1))
            if type(value) not in (float, int) or not math.isfinite(value) or not lo <= value <= hi:
                raise ValueError(f"Invalid {k}")


class Lattice:
    """Sparse graph of indexed latent variables: body × level × sublevel.

    Equal-weight, six-neighbour graph; flat and relabelled controls preserve
    node count and degree. Labels are metadata, not mechanisms or spatial axes.
    """
    def __init__(self, config=AggregateConfig()):
        config.validate()
        self.c = config
        self.n = config.bodies * config.levels * config.sublevels
        self.state = [0.0] * self.n
        self.root = 0
        self.remote = self.index(config.bodies // 2, 0, 0)
        self.pineal_port = self.index(0, 0, 1)
        self.optical_port = self.index(0, 1, 0)
        self.rows = self._graph()
        self.t = 0.0

    def index(self, body, level, sublevel):
        if not (0 <= body < self.c.bodies and 0 <= level < self.c.levels and 0 <= sublevel < self.c.sublevels):
            raise IndexError("Invalid lattice coordinate")
        return (body * self.c.levels + level) * self.c.sublevels + sublevel

    def coordinate(self, j):
        if type(j) is not int or not 0 <= j < self.n:
            raise IndexError("Invalid node")
        body, rem = divmod(j, self.c.levels * self.c.sublevels)
        level, sublevel = divmod(rem, self.c.sublevels)
        return body, level, sublevel

    def _graph(self):
        if self.c.topology == "flat":
            return [tuple((j + d) % self.n for d in (-3, -2, -1, 1, 2, 3)) for j in range(self.n)]
        b, levels, s = self.c.bodies, self.c.levels, self.c.sublevels
        rows = []
        for j in range(self.n):
            i, v, k = self.coordinate(j)
            rows.append((self.index((i-1)%b,v,k), self.index((i+1)%b,v,k),
                         self.index(i,(v-1)%levels,k), self.index(i,(v+1)%levels,k),
                         self.index(i,v,(k-1)%s), self.index(i,v,(k+1)%s)))
        if self.c.topology == "relabelled":
            # Permute node identifiers but leave external ports fixed; same graph degree,
            # different alignment with observed inputs/readout locations.
            rng = random.Random(self.c.seed + 901)
            perm = list(range(self.n))
            rng.shuffle(perm)
            mapped = [()] * self.n
            for j, row in enumerate(rows):
                mapped[perm[j]] = tuple(perm[k] for k in row)
            return mapped
        return rows

    def step(self, root_input=0.0, pineal_input=0.0, optical_input=0.0):
        if not all(math.isfinite(v) and -2 <= v <= 2 for v in (root_input, pineal_input, optical_input)):
            raise ValueError("Invalid virtual input")
        current = self.state
        gain = self.c.coupling
        next_state = []
        for j, row in enumerate(self.rows):
            injected = (root_input if j == self.root else 0.0) + (pineal_input if j == self.pineal_port else 0.0) + (optical_input if j == self.optical_port else 0.0)
            # Leaky diffusion with strictly bounded signed dimensionless states.
            target = clamp(.10 * current[j] + gain * sum(current[k] for k in row) / 6 + injected, -1, 1)
            next_state.append(relax(current[j], target, self.c.dt, .15))
        self.state = next_state
        self.t += self.c.dt

    def body_means(self):
        width = self.c.levels * self.c.sublevels
        return [mean(self.state[j:j+width]) for j in range(0, self.n, width)]

    def readout(self):
        # Fixed labelled output ports, not an observation of a physical dimension.
        return self.state[self.remote]

    def labelled_groups(self):
        averages = self.body_means()
        labels = APOMETRIA if self.c.taxonomy == "apometria" else tuple(p[1] for p in PRINCIPLES) if self.c.taxonomy == "blavatsky" else ()
        return [
            {"body": j+1, "principle": labels[j] if self.c.bodies == 7 and labels else f"Group {j+1}",
             "levels": self.c.levels, "sublevels": self.c.sublevels,
             "average_state": averages[j]}
            for j in range(self.c.bodies)
        ]


class AggregateOrganism:
    """Stateful extension wrapped around the existing physiological simulator."""
    def __init__(self, config=AggregateConfig(), physiology=None):
        config.validate()
        self.c = config
        self.organism = Organism(physiology or Scenario(seed=config.seed, duration=config.duration, dt=config.dt))
        if self.organism.c.dt != config.dt:
            raise ValueError("Physiological and latent steps must agree")
        self.lattice = Lattice(config)
        self.trace = []

    def step(self, stimulus=0.0, reward=0.0):
        feedback = self.c.feedback * self.lattice.readout()
        self.organism.step(clamp(stimulus + feedback, -2, 2), reward)
        physical = self.organism.trace[-1]
        root_input = self.c.feedforward * (physical["sensory_registration"] - .2)
        # Separate optional routes: hormonal context vs a synthetic optical signal.
        pineal_input = self.c.pineal_bridge * (self.organism.hormones["melatonin"] - .5)
        optical_input = self.c.optical_bridge * physical["optical_observable"]
        self.lattice.step(root_input, pineal_input, optical_input)
        self.trace.append(dict(t=physical["t"], groups=self.lattice.body_means(),
                               latent_readout=self.lattice.readout(), virtual_feedback=feedback,
                               neural=physical["sensory_registration"], attention=physical["attention_access"],
                               implicit_memory=physical["implicit_state"], pineal_input=pineal_input,
                               optical_input=optical_input))

    def summary(self):
        return dict(version=VERSION, config=asdict(self.c), architecture=self.lattice.labelled_groups(),
                    state_count=self.lattice.n, levels_total=self.c.bodies*self.c.levels,
                    node_states=self.lattice.state[:], traces=self.trace[:],
                    functional_readouts=self.organism.trace[-1] if self.organism.trace else {},
                    physiology=self.organism.summary(), **LIMITS)


def simulate(config=AggregateConfig(), physiology=None, pulse=True):
    model = AggregateOrganism(config, physiology)
    for k in range(round(config.duration/config.dt)):
        t = (k + .5)*config.dt
        model.step(.8 if pulse and 1 <= t < 1.4 else 0.0)
    return model.summary()


def design_trace(config, inputs):
    lattice = Lattice(config)
    out = []
    for signal in inputs:
        lattice.step(signal)
        out.append(lattice.readout())
    return out


def affine_fit(x, y):
    xm, ym = mean(x), mean(y)
    variance = sum((v-xm)**2 for v in x)
    beta = sum((a-xm)*(b-ym) for a,b in zip(x,y,strict=True))/variance if variance > 1e-24 else 0.0
    return ym-beta*xm, beta


def mse(x, y):
    return mean((a-b)**2 for a,b in zip(x,y,strict=True))


@lru_cache(maxsize=16)
def _structure_traces(seed):
    rng = random.Random(seed)
    inputs = [rng.choice((-.7,.7)) if k % 9 == 0 else 0.0 for k in range(360)]
    candidates = {str(n): AggregateConfig(seed=seed,bodies=n,levels=n,sublevels=n) for n in (3,5,7,9)}
    candidates["flat343"] = AggregateConfig(seed=seed,topology="flat")
    candidates["relabelled343"] = AggregateConfig(seed=seed,topology="relabelled")
    return {k:design_trace(c,inputs) for k,c in candidates.items()}

def structure_comparison(seed, generator):
    """Fit, select, then evaluate on successive held-out synthetic blocks."""
    rng = random.Random(seed+101001)
    traces = dict(_structure_traces(seed))
    truth = traces[generator] if generator != "null" else [0.0]*360
    amplitude = math.sqrt(mean((v-mean(truth))**2 for v in truth))
    noise = max(1e-5, .025*amplitude) if generator != "null" else .04
    obs = [v+rng.gauss(0,noise) for v in truth]
    trains, valid, heldout = slice(0,120), slice(120,240), slice(240,360)
    traces["null"] = [0.0]*len(truth)
    scores = {}
    for key, series in traces.items():
        a,beta=affine_fit(series[trains],obs[trains])
        predicted=[a+beta*v for v in series]
        scores[key]={"validation_mse":mse(predicted[valid],obs[valid]),
                     "test_mse":mse(predicted[heldout],obs[heldout]),"fit_scale":beta}
    winner=min(scores,key=lambda key:scores[key]["validation_mse"])
    # Predeclared synthetic practical threshold: 5% validation improvement over null.
    if scores[winner]["validation_mse"] >= .95*scores["null"]["validation_mse"]:
        winner="null"
    return dict(generator=generator,selected=winner,scores=scores,
                test_relative_improvement=1-scores[winner]["test_mse"]/max(1e-30,scores["null"]["test_mse"]),
                synthetic=True)


def poisson(rng, rate):
    if not math.isfinite(rate) or not 0 <= rate <= 80:
        raise ValueError("Poisson rate outside simulation range")
    if rate == 0:
        return 0
    threshold = math.exp(-rate)
    product = 1.0
    k = 0
    while product > threshold:
        product *= rng.random()
        k += 1
    return k-1


def photon_channel(seed, mode="transmitted", n=512, depth=.35):
    """Photon-count mock detector with separately injected leakage.
    The source is virtual, not measured pineal photon emission. Counts in
    arbitrary exposure windows; source and background independently specified.
    """
    if mode not in ("transmitted", "blocked", "dark", "leak", "passive"):
        raise ValueError("Unknown mode")
    if type(n) is not int or n < 64 or n > 4096 or not 0 <= depth <= 10:
        raise ValueError("Invalid detector config")
    target_rng = random.Random(seed)
    detector_rng = random.Random(seed+100003)
    bits = [target_rng.randrange(2) for _ in range(n)]
    trans = math.exp(-depth)
    counts = []
    for bit in bits:
        source = (3+24*bit) if mode in ("transmitted","blocked","leak") else 5 if mode=="passive" else 0
        signal = source*trans*.55 if mode in ("transmitted","passive") else 0
        background = 3+(.55*24*bit*trans if mode=="leak" else 0)  # deliberately target-correlated contamination
        counts.append(poisson(detector_rng, signal+background))
    cut=n//2
    lows=[v for v,bit in zip(counts[:cut],bits[:cut],strict=True) if bit==0]
    highs=[v for v,bit in zip(counts[:cut],bits[:cut],strict=True) if bit==1]
    midpoint=(mean(lows)+mean(highs))/2 if lows and highs else mean(counts[:cut])
    direction=1 if highs and lows and mean(highs)>=mean(lows) else -1
    predicted=[int(direction*(x-midpoint)>=0) for x in counts[cut:]]
    actual=bits[cut:]
    hits=sum(x==y for x,y in zip(predicted,actual,strict=True))
    return dict(mode=mode,accuracy=hits/len(actual),hits=hits,test_windows=len(actual),
                train_windows=cut,threshold=midpoint,transmission=trans,
                target_correlated_leak=mode=="leak", count_mean=mean(counts))


def photon_statistics(seed, n=2048):
    """Count statistics control, not optical phase/coherence identification."""
    rng=random.Random(seed)
    poisson_counts=[poisson(rng,5) for _ in range(n)]
    thermal_counts=[math.floor(math.log1p(-rng.random())/math.log(5/6)) for _ in range(n)]
    def g2(counts):
        mu=mean(counts)
        return mean(x*(x-1) for x in counts)/(mu*mu) if mu else 0.0
    return dict(poisson_g2=g2(poisson_counts),thermal_g2=g2(thermal_counts),
                phase_measured=False,synthetic=True)


def crystal_budget(pump_photons, wavelength_nm=800.0, conversion=0.0):
    """Ideal second-harmonic energy accounting, not calcite transduction in vivo.
    For even photon pairs, two pump photons can produce one at half wavelength.
    No conversion without pump. Conversion coefficient is an imposed toy input.
    """
    if not all(math.isfinite(v) for v in (pump_photons,wavelength_nm,conversion)) or pump_photons<0 or not 350<=wavelength_nm<=1300 or not 0<=conversion<=1:
        raise ValueError("Invalid optical inputs")
    h, c = 6.62607015e-34, 299792458
    energy = h*c/(wavelength_nm*1e-9)
    pump_remaining=pump_photons*(1-conversion)
    harmonic=pump_photons*conversion/2
    incoming=pump_photons*energy
    outgoing=pump_remaining*energy+harmonic*2*energy
    return dict(pump_photons=pump_photons,remaining_pump=pump_remaining,harmonic_photons=harmonic,
                wavelength_nm=wavelength_nm,harmonic_nm=wavelength_nm/2,incoming_j=incoming,outgoing_j=outgoing,
                residual_j=incoming-outgoing,conversion_assumed=conversion)


def published_psi_reference():
    """Published aggregate estimates only; use authors' standard errors.
    No raw observations, participant reanalysis or new inference from trial counts.
    """
    values=[(1,49.48,.26,37836),(2,49.65,.14,127000),(3,50.07,.11,217800)]
    rows=[]
    for study, accuracy, se, trials in values:
        rows.append(dict(study=study,accuracy_pct=accuracy,se_pct_points=se,trials_reported=trials,
                         normal_95_interval_pct=[accuracy-1.96*se,accuracy+1.96*se],
                         z_vs_chance=(accuracy-50)/se))
    return dict(source="https://doi.org/10.1371/journal.pone.0335330",
                data_type="published_aggregates_not_raw",rows=rows,
                study3_interval_contains_chance=rows[2]["normal_95_interval_pct"][0]<=50<=rows[2]["normal_95_interval_pct"][1],
                interpretation="Study 2 reverse-direction finding was not replicated in Study 3; no evidence of 7-level architecture.")


def published_optical_reference(seed=70419):
    """Published cheek observation vs a deliberately non-anatomical model readout.
    This is a gap audit, not a fit, physiological test or raw-data analysis.
    """
    base=AggregateConfig(seed=seed)
    recorded=[]
    for hour in (10,16):
        model=simulate(base,Scenario(seed=seed,hour=hour,duration=base.duration,dt=base.dt))
        recorded.append(model["physiology"]["emission_expected"])
    return dict(source="https://doi.org/10.1371/journal.pone.0006256",
                data_type="published_approximate_aggregate_not_raw",
                observation="cheek surface photon flux near 16:00 was about twice the 10:00 value",
                reported_peak_photons_per_cm2_per_s_approx=3000,
                observed_ratio_approx=2.0, simulated_generic_emission_ratio=recorded[1]/recorded[0],
                compared_hours=[10,16], anatomical_match=False, unit_match=False,
                interpretation="Gap audit only; the generic neural emission proxy is not a cheek flux model.")


def benchmark(repeats=16, seed=70419):
    if type(repeats) is not int or not 1<=repeats<=64 or type(seed) is not int or not 0<=seed<2**32-repeats:
        raise ValueError("Invalid benchmark size/seed")
    specs={
        "AGG-01":("343 indexed states","count equals 343",lambda x:x==343),
        "AGG-02":("Bounded latent dynamics","max abs state <= 1",lambda x:x<=1),
        "AGG-03":("Virtual propagation","remote response > 1e-7",lambda x:x>1e-7),
        "AGG-04":("Blocked lattice","remote response = 0",lambda x:x==0),
        "AGG-05":("Physical trace independent when feedback blocked","maximum difference = 0",lambda x:x==0),
        "AGG-06":("Injected feedback sensitivity","physical difference > 1e-8",lambda x:x>1e-8),
        "AGG-07":("Pineal bridge ablation","latent difference > 1e-7",lambda x:x>1e-7),
        "AGG-08":("Optical bridge ablation","latent difference > 1e-7",lambda x:x>1e-7),
        "AGG-09":("Degree preserved in flat/relabelled controls","degree delta = 0",lambda x:x==0),
        "AGG-10":("Taxonomy change without changing equations","maximum latent difference = 0",lambda x:x==0),
        "STRUCT-01":("Known septenary generator recovery","selected 7 on validation",lambda x:x==1),
        "STRUCT-02":("Known fivefold generator recovery","selected 5 on validation",lambda x:x==1),
        "STRUCT-03":("Known flat generator recovery","selected flat343 on validation",lambda x:x==1),
        "STRUCT-04":("Null design generalization","no >5% improvement in held-out MSE",lambda x:x<=.05),
        "OPT-01":("Virtual optical receiver","held-out accuracy > .75",lambda x:x>.75),
        "OPT-02":("Opaque barrier","held-out accuracy in [.40,.60]",lambda x:abs(x-.5)<=.1),
        "OPT-03":("Ambient target leakage","held-out accuracy > .75",lambda x:x>.75),
        "OPT-04":("High depth attenuation","low-depth minus depth-5 accuracy > .1",lambda x:x>.1),
        "OPT-05":("No pump, no harmonic","harmonic counts = 0",lambda x:x==0),
        "OPT-06":("Ideal harmonic energy conservation","relative residual < 1e-12",lambda x:x<1e-12),
        "OPT-07":("Passive emission, independent targets","accuracy in [.40,.60]",lambda x:abs(x-.5)<=.1),
        "OPT-08":("Dark detector independent targets","accuracy in [.40,.60]",lambda x:abs(x-.5)<=.1),
        "OPT-09":("Thermal vs Poisson count statistic","thermal g2 minus Poisson g2 > .5",lambda x:x>.5),
    }
    results={k:[] for k in specs}
    model_selection=[]
    for s in range(seed,seed+repeats):
        c=AggregateConfig(seed=s)
        a=simulate(c)
        no=simulate(replace(c,coupling=0))
        linked=simulate(replace(c,feedback=.8))
        pineal=simulate(replace(c,pineal_bridge=.7))
        optical=simulate(replace(c,optical_bridge=.7))
        results["AGG-01"].append(a["state_count"])
        results["AGG-02"].append(max(abs(x) for x in a["node_states"]))
        results["AGG-03"].append(max(abs(x["latent_readout"]) for x in a["traces"]))
        results["AGG-04"].append(max(abs(x["latent_readout"]) for x in no["traces"]))
        results["AGG-05"].append(max(abs(x["neural"]-y["neural"]) for x,y in zip(a["traces"],no["traces"],strict=True)))
        results["AGG-06"].append(max(abs(x["neural"]-y["neural"]) for x,y in zip(a["traces"],linked["traces"],strict=True)))
        results["AGG-07"].append(max(abs(x-y) for x,y in zip(a["node_states"],pineal["node_states"],strict=True)))
        results["AGG-08"].append(max(abs(x-y) for x,y in zip(a["node_states"],optical["node_states"],strict=True)))
        results["AGG-09"].append(max(abs(len(row)-6) for mode in ("layered","flat","relabelled") for row in Lattice(replace(c,topology=mode)).rows))
        renamed=simulate(replace(c,taxonomy="blavatsky"))
        results["AGG-10"].append(max(abs(x-y) for x,y in zip(a["node_states"],renamed["node_states"],strict=True)))
        selected={g:structure_comparison(s,g) for g in ("7","5","flat343","null")}
        model_selection.append({"seed":s,**selected})
        for key,g in (("STRUCT-01","7"),("STRUCT-02","5"),("STRUCT-03","flat343")):
            results[key].append(int(selected[g]["selected"]==g))
        results["STRUCT-04"].append(selected["null"]["test_relative_improvement"])
        p=photon_channel(s)
        results["OPT-01"].append(p["accuracy"])
        results["OPT-02"].append(photon_channel(s,"blocked")["accuracy"])
        results["OPT-03"].append(photon_channel(s,"leak")["accuracy"])
        results["OPT-04"].append(p["accuracy"]-photon_channel(s,depth=5)["accuracy"])
        results["OPT-05"].append(crystal_budget(0,conversion=.5)["harmonic_photons"])
        ledger=crystal_budget(1000,wavelength_nm=800,conversion=.3)
        results["OPT-06"].append(abs(ledger["residual_j"])/ledger["incoming_j"])
        results["OPT-07"].append(photon_channel(s,"passive")["accuracy"])
        results["OPT-08"].append(photon_channel(s,"dark")["accuracy"])
        statistics=photon_statistics(s)
        results["OPT-09"].append(statistics["thermal_g2"]-statistics["poisson_g2"])
    rows=[]
    for key,(label,criterion,check) in specs.items():
        vals=results[key]
        met=sum(check(x) for x in vals)
        rows.append(dict(id=key,title=label,criterion=criterion,met=met,runs=repeats,mean=mean(vals),
                         min=min(vals),max=max(vals),values=vals,evidence="synthetic_control_only"))
    return dict(version=VERSION,seed=seed,repeats=repeats,families=len(rows),evaluations=len(rows)*repeats,
                met=sum(x["met"] for x in rows),not_met=sum(x["runs"]-x["met"] for x in rows),
                results=rows,structure_comparisons=model_selection,published_psi=published_psi_reference(),
                published_optical=published_optical_reference(seed),**LIMITS)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark",action="store_true")
    parser.add_argument("--repeats",type=int,default=16)
    parser.add_argument("--seed",type=int,default=70419)
    parser.add_argument("--config",type=Path)
    args=parser.parse_args()
    try:
        if args.config and args.config.stat().st_size>16384:
            raise ValueError("Config exceeds 16 KiB")
        config=AggregateConfig(**json.loads(args.config.read_text())) if args.config else AggregateConfig(seed=args.seed)
        data=benchmark(args.repeats,args.seed) if args.benchmark else simulate(config)
        print(json.dumps(data,ensure_ascii=False,allow_nan=False,indent=2))
    except (ValueError,TypeError,OSError) as exc:
        parser.exit(2,f"{exc}\n")


if __name__=="__main__":
    main()
