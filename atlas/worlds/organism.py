"""NEXUS Organism 0.3: a stateful experimental simulation, not a biological replica.

Dimensionless neural, endocrine, resource and information variables. No clinical
recommendations, physical interventions, subjective-experience measurements or
external actions. Mechanistic injection is never treated as empirical evidence.
"""
from __future__ import annotations

import argparse
import json
import math
import random
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from statistics import mean

from atlas.worlds.neural_dynamics import BRAIN, BRAIN_LINKS, Config, clamp, endocrine_profile, relax, sigmoid

VERSION = "0.3.0"
N = 18  # Nine regions, each with two local neural populations.
CHANNELS = ("chemical", "electric", "magnetic", "optical", "latent")
LIMITS = {
    "medium": "synthetic_only",
    "subjective_experience_measure": None,
    "external_validation": False,
    "operational_promotion": False,
}


@dataclass(frozen=True)
class Scenario:
    seed: int = 43017
    duration: float = 5.0
    dt: float = .05
    chemical: float = .8
    electric: float = .12
    magnetic: float = 0.0
    optical: float = 0.0
    latent: float = 0.0
    shared: float = .12
    glia: float = .8
    plasticity: float = .12
    resource_input: float = 1.0
    pulse: float = .8
    optical_depth: float = 1.0
    hour: float = 2.0
    night_light: float = 0.0
    stress: float = .2
    attention: float = .5
    body_feedback: float = 1.0

    def validate(self):
        if type(self.seed) is not int or not 0 <= self.seed < 2**32:
            raise ValueError("Invalid seed")
        limits = dict(duration=(3, 15), dt=(.025, .1), hour=(0, 23.99),
                      optical_depth=(0, 10), pulse=(0, 2))
        for key, value in asdict(self).items():
            if key == "seed":
                continue
            lo, hi = limits.get(key, (0, 1))
            if type(value) not in (float, int) or not math.isfinite(value) or not lo <= value <= hi:
                raise ValueError(f"Invalid {key}")


def weights():
    """Directed weights: empirical calibration deliberately absent."""
    result = [[(j ^ 1, .5)] for j in range(N)]
    for source, target, strength in BRAIN_LINKS:
        for micro in (0, 1):
            result[2 * target + micro].append((2 * source + micro, strength))
    return [[(k, v / sum(x[1] for x in row)) for k, v in row] for row in result]


class Organism:
    """Time-evolving, resource-limited organism with state and feedback."""
    def __init__(self, scenario=Scenario()):
        scenario.validate()
        self.c = scenario
        self.rng = random.Random(scenario.seed)
        self.t = 0.0
        self.activity = [.12 + .04 * self.rng.random() for _ in range(N)]
        self.glu = [.12] * N
        self.gaba = [.1] * N
        self.glia = [.35] * N
        self.redox = [.15] * N
        self.memory = [.08] * N
        self.voltage = [.18] * N
        self.adaptation = [.08] * N
        self.weights = weights()
        self.initial_weights = [row[:] for row in self.weights]
        self.reserve = 3.0
        self.energy = [.4] * N
        self.total_input = self.total_spent = 0.0
        self.initial_energy = self.reserve + sum(self.energy)
        self.heart = self.breathing = self.vagal = .4
        self.dopamine = self.serotonin = self.noradrenaline = self.acetylcholine = .3
        self.trace = []
        self.photon_count = 0.0
        profile = endocrine_profile(Config(hour=scenario.hour, night_light=scenario.night_light,
                                          stress=scenario.stress))
        self.hormones = profile[min(479, math.floor(scenario.hour / .05 + .5))]

    def step(self, stimulus=0.0, reward=0.0):
        if not (math.isfinite(stimulus) and -2 <= stimulus <= 2 and math.isfinite(reward) and -1 <= reward <= 1):
            raise ValueError("Invalid virtual stimulus or reward")
        c, dt = self.c, self.c.dt
        self.t += dt
        # Supply and dissipation in one conserved arbitrary energy-credit ledger.
        supply = c.resource_input * dt * .75
        self.reserve += supply
        self.total_input += supply
        perfusion = (1 - c.body_feedback) * .6 + c.body_feedback * clamp(.25 + .45 * self.heart + .3 * self.breathing)
        for j in range(N):
            transfer = min(self.reserve, dt * .11 * perfusion, max(0.0, 1 - self.energy[j]))
            self.reserve -= transfer
            self.energy[j] += transfer
            spending = min(self.energy[j], dt * (.025 + .105 * self.activity[j]))
            self.energy[j] -= spending
            self.total_spent += spending
        # Separate observable fields, synthetically scaled, not physical SI measurements.
        electrical = [v - .18 for v in self.voltage]
        magnetic = [self.activity[j] - self.activity[j ^ 1] for j in range(N)]
        optical = [r * math.exp(-c.optical_depth) for r in self.redox]
        self.photon_count += dt * sum(self.redox) * 80  # rate assumption, not photon measurement
        old = self.activity[:]
        shared = c.shared * math.sin(2 * math.pi * 1.6 * self.t)
        self.noradrenaline = relax(self.noradrenaline, clamp(.2 + .5 * c.stress + .3 * abs(stimulus) * c.body_feedback), dt, .5)
        self.dopamine = relax(self.dopamine, clamp(.3 + .35 * reward), dt, .8)
        self.serotonin = relax(self.serotonin, clamp(.2 + .35 * self.hormones["arousal"] + .2 * (.4 + c.body_feedback * (self.vagal - .4))), dt, 1)
        self.acetylcholine = relax(self.acetylcholine, .2 + .55 * c.attention, dt, .5)
        next_activity = []
        for j in range(N):
            network = sum(w * (self.glu[k] - .55 * self.gaba[k]) for k, w in self.weights[j])
            # Local field / optical couplings only; latent channel a deliberately injected edge.
            neighbour = j ^ 1
            e_c = c.electric * (electrical[neighbour])
            m_c = c.magnetic * magnetic[neighbour]
            o_c = c.optical * optical[neighbour]
            latent = c.latent * (old[0] - .15) if j == N - 1 else 0.0
            sensor = stimulus if j == 0 else 0.0
            body = .08 * (self.hormones["arousal"] - .4) + .04 * (self.serotonin - .3)
            gate = .7 + .3 * self.acetylcholine if j in (0, 1, 2, 3) else 1.0
            drive = (.03 + sensor * gate + c.chemical * network + e_c + m_c + o_c
                     + latent + shared + self.rng.uniform(-.012, .012) + body
                     + .20 * self.memory[j] + .13 * (self.dopamine - .3))
            target_v = sigmoid(5 * (drive + .95 * old[j] - 1.3 * self.gaba[j] - .55 * self.adaptation[j] - .16))
            self.voltage[j] = relax(self.voltage[j], target_v, dt, .09)
            next_activity.append(relax(old[j], self.voltage[j] * clamp(self.energy[j] / .2), dt, .08))
        self.activity = next_activity
        for j in range(N):
            # Astrocyte-like uptake / metabolic support, not cell-resolved biochemistry.
            self.glia[j] = relax(self.glia[j], clamp(.18 + .6 * old[j]), dt, .7)
            self.glu[j] = relax(self.glu[j], clamp(old[j] * (1 - .55 * c.glia * self.glia[j])), dt, .08)
            self.gaba[j] = relax(self.gaba[j], clamp(.15 + .65 * old[j]), dt, .12)
            self.memory[j] = relax(self.memory[j], old[j], dt, 1.2)
            self.adaptation[j] = relax(self.adaptation[j], old[j], dt, .6)
            self.redox[j] = relax(self.redox[j], clamp(.1 + .6 * old[j] + .2 * (1 - self.energy[j])), dt, .5)
            # Weight dynamics only on existing edges, bounded around initial value.
            self.weights[j] = [
                (k, clamp(w + dt * c.plasticity * ((old[j] - .2) * (old[k] - .2) - .2 * (w - base)),
                          0, 2 * base))
                for (k, w), (_, base) in zip(self.weights[j], self.initial_weights[j], strict=True)
            ]
        self.heart = relax(self.heart, clamp(.35 + .27 * self.noradrenaline - .18 * self.vagal), dt, .8)
        self.breathing = relax(self.breathing, clamp(.3 + .4 * mean(self.activity) + .2 * c.stress), dt, .8)
        self.vagal = relax(self.vagal, clamp(.6 - .3 * self.noradrenaline + .15 * self.breathing), dt, 1.3)
        # Information-processing readouts. None measures conscious experience.
        self.trace.append({
            "t": self.t, "activity": self.activity[:], "region_activity": [mean(self.activity[j:j+2]) for j in range(0, N, 2)],
            "energy": mean(self.energy), "redox": mean(self.redox), "glutamate": mean(self.glu),
            "gaba": mean(self.gaba), "glial": mean(self.glia), "memory": mean(self.memory),
            "sensory_registration": self.activity[0], "attention_access": mean(self.activity[4:8]) * c.attention,
            "implicit_state": mean(self.memory), "decision_readout": self.activity[16] - self.activity[17],
            "affective_readout": self.dopamine - self.noradrenaline,
            "cardiac": self.heart, "respiratory": self.breathing, "autonomic": self.vagal,
            "electric_observable": mean(abs(x) for x in electrical),
            "magnetic_observable": mean(abs(x) for x in magnetic),
            "optical_observable": mean(optical),
        })

    def summary(self):
        last = self.trace[-1] if self.trace else {}
        residual = self.initial_energy + self.total_input - self.total_spent - sum(self.energy) - self.reserve
        return {
            "version": VERSION, "config": asdict(self.c), "regions": list(BRAIN), "populations": N,
            "time_s": self.t, "state": last, "hormones": self.hormones,
            "neurochemistry": dict(dopamine=self.dopamine, serotonin=self.serotonin,
                                  noradrenaline=self.noradrenaline, acetylcholine=self.acetylcholine),
            "energy_ledger": dict(initial=self.initial_energy, inflow=self.total_input, dissipation=self.total_spent,
                                  reserve=self.reserve, cellular=sum(self.energy), residual=residual),
            "emission_expected": self.photon_count, "trace": self.trace[:],
            **LIMITS,
        }


def simulate(scenario=Scenario(), pulse=True, reward=0.0):
    o = Organism(scenario)
    for k in range(round(scenario.duration / scenario.dt)):
        t = (k + .5) * scenario.dt
        o.step(scenario.pulse if pulse and 1 <= t < 1.4 else 0.0, reward if 1 <= t < 1.4 else 0.0)
    return o.summary()


def paired(c):
    a, b = simulate(c, False), simulate(c, True)
    samples = [(x, y) for x, y in zip(a["trace"], b["trace"], strict=True) if x["t"] > 1]
    return [mean(abs(x["activity"][j] - y["activity"][j]) for x, y in samples) for j in range(N)]


def isolated(c):
    return replace(c, chemical=0, electric=0, magnetic=0, optical=0, latent=0, plasticity=0, body_feedback=0)


def communication(seed, channel, n=256):
    """Blind binary target test with independent target/noise draws.
    Known channels, blocked channel, common input, and injected receiver leakage.
    This is an apparatus benchmark, not an experiment on people or the paranormal.
    """
    rng = random.Random(seed)
    targets = [rng.choice((-1, 1)) for _ in range(n)]
    noise = [rng.gauss(0, 1) for _ in range(n)]
    common = [rng.gauss(0, .8) for _ in range(n)]
    gains = {"null": 0, "optical_mock": 1.2, "electric_mock": .9, "magnetic_mock": .6,
             "blocked": 0, "remote_injected": .8, "leak": 1.2, "common_only": 0}
    gain = gains[channel]
    decoded = [1 if gain * bit + eps + (common[j] if channel == "common_only" else 0) > 0 else -1
               for j, (bit, eps) in enumerate(zip(targets, noise, strict=True))]
    hits = sum(x == y for x, y in zip(targets, decoded, strict=True))
    # Exact one-sided binomial tail under independent unbiased targets.
    p = sum(math.comb(n, k) for k in range(hits, n + 1)) / 2**n
    return {"hits": hits, "n": n, "accuracy": hits / n, "p_null": p,
            "injected": gain > 0, "channel": channel}


def teleportation(theta, phase):
    """Explicit ideal qubit state + four Bell outcomes. No transport of matter."""
    a = complex(math.cos(theta / 2))
    b = math.sin(theta / 2) * complex(math.cos(phase), math.sin(phase))
    outcomes = [(a, b), (a, -b), (b, a), (-b, a)]
    # Apply actual inverse Pauli operations to each branch.
    first, second, third, fourth = outcomes
    corrections = [first, (second[0], -second[1]), (third[1], third[0]), (fourth[1], -fourth[0])]
    fidelity = [abs(a.conjugate() * x + b.conjugate() * y)**2 for x, y in corrections]
    blind = sum(abs(a.conjugate() * x + b.conjugate() * y)**2 for x, y in outcomes) / 4
    return {"with_classical_bits": mean(fidelity), "without_classical_bits": blind,
            "branch_probabilities": [.25] * 4, "matter_transported": 0.0}


def scale_test(seed):
    """Compare a known recursive stochastic cascade to shuffled increments."""
    rng = random.Random(seed)
    levels = [0.0] * 8
    x = []
    for j in range(1024):
        for k in range(8):
            if j % (2**k) == 0:
                levels[k] = rng.gauss(0, 1) * (2**(.25*k))
        x.append(sum(levels))
    proxy = x[:]
    rng.shuffle(proxy)

    def variance_ratio(series):
        def block_variance(size):
            block = [mean(series[j:j+size]) for j in range(0, len(series), size)]
            mu = mean(block)
            return mean((v - mu)**2 for v in block)
        return block_variance(32) / block_variance(1)
    return variance_ratio(x), variance_ratio(proxy)


def regulation(seed, topology, shock=True, regulators=5):
    """Generic five-state control network inspired by cyclic traditions.
    Nodes are abstract regulators, NOT literal organs, doshas or qi.
    """
    rng = random.Random(seed)
    if regulators not in (3, 5):
        raise ValueError("Use three or five abstract regulators")
    x = [.5 + rng.uniform(-.05, .05) for _ in range(regulators)]
    order = list(range(regulators))
    if topology == "shuffled":
        rng.shuffle(order)
    errors = []
    for k in range(180):
        old = x[:]
        for j in range(regulators):
            predecessor = order[(order.index(j) - 1) % regulators]
            opposing = order[(order.index(j) - 2) % regulators]
            linkage = .2 * (old[predecessor] - .5) - .15 * (old[opposing] - .5)
            if topology == "independent":
                linkage = 0
            forcing = .35 if shock and j == 0 and 30 <= k < 40 else 0
            x[j] = relax(old[j], clamp(.5 + linkage + forcing), .05, .4)
        if k >= 40:
            errors.append(mean(abs(v - .5) for v in x))
    return mean(errors)


def routing_test(seed, rewired=False):
    """Five abstract nodes, equal degree and weights, different labeled routes."""
    rng = random.Random(seed)
    route = [0, 1, 2, 3, 4] if not rewired else [0, 3, 2, 1, 4]
    x = [rng.uniform(0, .01) for _ in route]
    unsigned = [0.0] * 5
    for k in range(80):
        old = x[:]
        for j in route:
            pred = route[(route.index(j) - 1) % 5]
            x[j] = relax(old[j], clamp(.6 * old[pred] + (.8 if j == 0 and k < 8 else 0)), .05, .18)
        for j in route:
            unsigned[j] += x[j] * .05
    return unsigned[1]


def material_ledger(seed, injected=False, n=128):
    """Virtual balance with blinded mass transfer, drift and artificial extra source."""
    rng = random.Random(seed)
    discrepancies = []
    for _ in range(n):
        transfer, drift = rng.uniform(0, .2), rng.gauss(0, .005)
        extra = .04 if injected else 0.0
        left, right = 1 - transfer, 1 + transfer + extra
        discrepancies.append(left + right - 2 + drift)
    return mean(discrepancies)


def latent_equivalence(seed):
    """Two ontological labels with identical measurement equations are not identifiable."""
    rng = random.Random(seed)
    external = [rng.gauss(0, .15) for _ in range(128)]
    baseline = [rng.gauss(.3, .04) for _ in external]
    # Same numerical transfer, alternative names only.
    shared_environment = [x + .2 * y for x, y in zip(baseline, external, strict=True)]
    extra_dimension = [x + .2 * y for x, y in zip(baseline, external, strict=True)]
    return max(abs(x-y) for x, y in zip(shared_environment, extra_dimension, strict=True))


def decay_check(seed):
    """Dimensionless decay of abstract counts, separate from neural dynamics."""
    rng = random.Random(seed)
    n = 512
    return sum(rng.expovariate(math.log(2)) > 1 for _ in range(n)) / n


def published_reference():
    """Compare simple predictors with published aggregate ED50 values, not raw data.
    Phillips et al., PNAS 2019, DOI 10.1073/pnas.1901824116, Fig. 1.
    The hour-3 value is held out of the log-linear fit, not an independent cohort.
    """
    hour1, hour2, hour3 = 13.47, 19.38, 38.89
    constant = hour2
    log_linear = hour2 ** 2 / hour1
    return {
        "source": "https://doi.org/10.1073/pnas.1901824116",
        "data_type": "published_aggregate_not_raw",
        "population_n": 55,
        "unit": "lux",
        "overall_ed50": 24.60,
        "individual_ed50_range": [6.0, 349.8],
        "hourly_ed50_after_dlmo": [hour1, hour2, hour3],
        "hour3_test": {
            "observed_lux": hour3, "constant_last_hour_lux": constant,
            "log_linear_from_hours_1_2_lux": log_linear,
            "constant_relative_error": abs(constant - hour3) / hour3,
            "log_linear_relative_error": abs(log_linear - hour3) / hour3,
            "exploratory_20pct_criterion_met": abs(log_linear - hour3) / hour3 <= .2,
        },
        "limit": "Same-cohort aggregate; not independent replication or calibration of Organism hormone indices.",
    }


def score_battery(repeats=16, seed=43017):
    if type(repeats) is not int or not 1 <= repeats <= 64:
        raise ValueError("repeats 1–64")
    if type(seed) is not int or not 0 <= seed <= 2**32 - repeats:
        raise ValueError("seed out of range")
    # Criterion definitions committed with code before external data; thresholds synthetic.
    tests = {
        "BIO-01": ("Chemical transmission", "remote paired effect > 0.0001", lambda x: x > .0001),
        "BIO-02": ("Electrical local feedback", "paired neighbour effect > 0.0001", lambda x: x > .0001),
        "BIO-03": ("Magnetic injected feedback", "paired neighbour effect > 0.0001", lambda x: x > .0001),
        "BIO-04": ("Optical injected feedback", "paired neighbour effect > 0.00001", lambda x: x > .00001),
        "BIO-05": ("All transfer channels blocked", "remote effect < 1e-12", lambda x: x < 1e-12),
        "BIO-06": ("Optical attenuation", "effect at depth 0 minus depth 5 > 0", lambda x: x > 0),
        "BIO-07": ("Glial uptake", "glutamate without glia minus with glia > 0", lambda x: x > 0),
        "BIO-08": ("Resource conservation", "absolute ledger residual < 1e-10", lambda x: x < 1e-10),
        "BIO-09": ("Pineal light response", "night melatonin minus light-exposed > 0", lambda x: x > 0),
        "BIO-10": ("Stress endocrine response", "high minus low stress cortisol > 0", lambda x: x > 0),
        "BIO-11": ("Resource deprivation", "energy difference supplied minus depleted > 0", lambda x: x > 0),
        "BIO-12": ("Indirect body-mediated response", "remote effect with body feedback restored > 0", lambda x: x > 0),
        "COG-01": ("Implicit trace after pulse", "paired memory difference > 0", lambda x: x > 0),
        "COG-02": ("Reward modulation", "dopamine difference > 0", lambda x: x > 0),
        "COG-03": ("Sensory attention gate", "paired sensory response high attention minus low > 0", lambda x: x > 0),
        "SCALE-01": ("Recursive cascade versus shuffle", "block variance ratio difference > 0", lambda x: x > 0),
        "PHYS-01": ("Ideal qubit state transfer", "corrected fidelity > 0.99999", lambda x: x > .99999),
        "PHYS-02": ("No classical message", "unconditioned fidelity = 0.5", lambda x: abs(x-.5) < 1e-10),
        "PHYS-03": ("Abstract half-life control", "survival within 0.08 of 0.5", lambda x: abs(x-.5) < .08),
        "ANI-01": ("Random target isolated", "accuracy within 0.10 of chance", lambda x: abs(x-.5) < .1),
        "ANI-02": ("Optical mock positive control", "accuracy > 0.72", lambda x: x > .72),
        "ANI-03": ("Electric mock positive control", "accuracy > 0.70", lambda x: x > .70),
        "ANI-04": ("Magnetic mock positive control", "accuracy > 0.62", lambda x: x > .62),
        "ANI-05": ("Blocked mock", "accuracy within 0.10 of chance", lambda x: abs(x-.5) < .1),
        "ANI-06": ("Remote injected edge", "accuracy > 0.68", lambda x: x > .68),
        "ANI-07": ("Receiver leakage", "accuracy > 0.72 despite leakage", lambda x: x > .72),
        "ANI-08": ("Common environment", "accuracy within 0.10 of chance", lambda x: abs(x-.5) < .1),
        "ANI-09": ("Material budget no source", "absolute imbalance < 0.003", lambda x: abs(x) < .003),
        "ANI-10": ("Material injected source", "imbalance > 0.03", lambda x: x > .03),
        "ANI-11": ("Latent channel injection", "remote paired effect > 0.0001", lambda x: x > .0001),
        "ANI-12": ("Extra dimension versus environment relabeling", "difference = 0 for identical measurement equations", lambda x: x == 0),
        "TRAD-01": ("Five-regulator topology versus independent", "lower post-shock error in cycle (exploratory criterion)", lambda x: x > 0),
        "TRAD-02": ("Five-regulator relabeling versus cycle", "absolute error difference < 0.001", lambda x: abs(x) < .001),
        "TRAD-03": ("Three-regulator cyclic model versus independent", "lower post-shock error in triad (exploratory criterion)", lambda x: x > 0),
        "TRAD-04": ("Abstract routing versus matched topology", "labeled endpoint response difference > 0.01", lambda x: x > .01),
        "ANI-13": ("Unaccounted energy-source injection", "ledger discrepancy above 0.03 credits", lambda x: x > .03),
    }
    values = {k: [] for k in tests}
    for s in range(seed, seed + repeats):
        c = Scenario(seed=s)
        iso = isolated(c)
        base = simulate(c, False)
        trial = simulate(c, True)
        values["BIO-01"].append(mean(paired(replace(iso, chemical=.8))[1:]))
        values["BIO-02"].append(paired(replace(iso, electric=.7))[1])
        values["BIO-03"].append(paired(replace(iso, magnetic=.7))[1])
        values["BIO-04"].append(paired(replace(iso, optical=.7))[1])
        values["BIO-05"].append(max(paired(iso)[1:]))
        values["BIO-06"].append(paired(replace(iso, optical=.7, optical_depth=0))[1] -
                                paired(replace(iso, optical=.7, optical_depth=5))[1])
        values["BIO-07"].append(simulate(replace(c, glia=0))["state"]["glutamate"] - trial["state"]["glutamate"])
        values["BIO-08"].append(abs(trial["energy_ledger"]["residual"]))
        values["BIO-09"].append(trial["hormones"]["melatonin"] - simulate(replace(c, night_light=1))["hormones"]["melatonin"])
        values["BIO-10"].append(simulate(replace(c, stress=1))["hormones"]["cortisol"] -
                                simulate(replace(c, stress=0))["hormones"]["cortisol"])
        values["BIO-11"].append(trial["state"]["energy"] - simulate(replace(c, resource_input=0))["state"]["energy"])
        values["COG-01"].append(abs(trial["state"]["memory"] - base["state"]["memory"]))
        values["COG-02"].append(simulate(c, reward=1)["neurochemistry"]["dopamine"] - trial["neurochemistry"]["dopamine"])
        values["COG-03"].append(paired(replace(c, attention=1))[0] - paired(replace(c, attention=0))[0])
        values["BIO-12"].append(max(paired(replace(iso, body_feedback=1))[1:]))
        cascade, shuffled = scale_test(s)
        values["SCALE-01"].append(cascade - shuffled)
        q = teleportation((s % 17) / 17 * math.pi, (s % 11) / 11 * 2 * math.pi)
        values["PHYS-01"].append(q["with_classical_bits"])
        values["PHYS-02"].append(q["without_classical_bits"])
        values["PHYS-03"].append(decay_check(s))
        for key, channel in zip(("ANI-01", "ANI-02", "ANI-03", "ANI-04", "ANI-05", "ANI-06", "ANI-07", "ANI-08"),
                                ("null", "optical_mock", "electric_mock", "magnetic_mock", "blocked", "remote_injected", "leak", "common_only"), strict=True):
            values[key].append(communication(s, channel)["accuracy"])
        values["ANI-09"].append(material_ledger(s))
        values["ANI-10"].append(material_ledger(s, True))
        values["ANI-11"].append(paired(replace(iso, latent=.6))[-1])
        values["ANI-12"].append(latent_equivalence(s))
        values["TRAD-01"].append(regulation(s, "independent") - regulation(s, "cycle"))
        values["TRAD-02"].append(regulation(s, "shuffled") - regulation(s, "cycle"))
        values["TRAD-03"].append(regulation(s, "independent", regulators=3) - regulation(s, "cycle", regulators=3))
        values["TRAD-04"].append(routing_test(s) - routing_test(s, rewired=True))
        # Same readout, an unlogged 0.04 credit contribution, deliberately injected.
        values["ANI-13"].append(abs(trial["energy_ledger"]["residual"] - .04))
    rows = []
    for key, (label, criterion, passes) in tests.items():
        vv = values[key]
        met = sum(passes(v) for v in vv)
        rows.append(dict(id=key, title=label, criterion=criterion, runs=repeats, met=met,
                         mean=mean(vv), minimum=min(vv), maximum=max(vv), values=vv,
                         outcome="all_met" if met==repeats else "mixed" if met else "none_met",
                         evidence="synthetic_control_only"))
    return dict(version=VERSION, design="Organism v0.3 synthetic exploratory battery",
                seed=seed, repeats=repeats, test_families=len(rows), family_replications=len(rows)*repeats,
                met=sum(r["met"] for r in rows), not_met=sum(r["runs"]-r["met"] for r in rows),
                results=rows, communication_trials_per_channel_per_seed=256,
                published_reference=published_reference(),
                **LIMITS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", action="store_true")
    parser.add_argument("--repeats", type=int, default=16)
    parser.add_argument("--seed", type=int, default=43017)
    parser.add_argument("--config", type=Path)
    args = parser.parse_args()
    try:
        if args.config and args.config.stat().st_size > 16384:
            raise ValueError("Config exceeds 16 KiB")
        config = Scenario(**json.loads(args.config.read_text())) if args.config else Scenario(seed=args.seed)
        result = score_battery(args.repeats, args.seed) if args.benchmark else simulate(config)
        print(json.dumps(result, allow_nan=False, ensure_ascii=False, indent=2))
    except (ValueError, TypeError, OSError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()
