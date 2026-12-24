"""NEXUS v0.5: synchronized organism, inference, world and controlled interventions.

All observations, targets, tensions and resources here are simulated. The
aggregate is a configurable graph of virtual states, not a measured dimension.
"""
from __future__ import annotations

import argparse
import json
import math
import random
from collections import deque
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from statistics import mean

from atlas.worlds.aggregate import AggregateConfig, AggregateOrganism
from atlas.worlds.neural_dynamics import clamp
from atlas.worlds.organism import Scenario
from atlas.worlds.neural_dynamics import Config, endocrine_profile

VERSION = "0.5.0"
REGIMES = ("low", "medium", "high", "shared_artifact", "blind_shift", "injected_control", "ramp")
CHANNELS = ("sensory", "electrical", "optical", "latent")
TENSIONS = {"low": .15, "medium": .50, "high": .85, "shared_artifact": .85,
            "blind_shift": .85, "injected_control": .50, "ramp": .15}
# Simulator parameters, not empirical sensory/photonic reliabilities.
RATES = {"low": (.90, .79, .66), "medium": (.78, .70, .61), "high": (.62, .65, .55)}
MODES = ("sensory", "naive", "adaptive", "memory", "embodied")
PERSISTENCE = .87


@dataclass(frozen=True)
class IntegrationConfig:
    seed: int = 50923
    regime: str = "medium"
    steps: int = 120
    dt: float = .05
    bodies: int = 7
    levels: int = 7
    sublevels: int = 7
    latent_feedback: float = 0.0
    pineal_bridge: float = 0.0
    optical_bridge: float = 0.0
    latent_channel: bool = False
    actuation: bool = True

    def validate(self):
        if type(self.seed) is not int or not 0 <= self.seed < 2**31:
            raise ValueError("seed must be a nonnegative 31-bit integer")
        if self.regime not in REGIMES:
            raise ValueError("Unknown regime")
        if type(self.steps) is not int or not 60 <= self.steps <= 300:
            raise ValueError("steps must be 60–300")
        if type(self.dt) not in (int, float) or not math.isfinite(self.dt) or not .025 <= self.dt <= .1 or not 3 <= self.steps*self.dt <= 15:
            raise ValueError("Simulated duration must be 3–15 seconds")
        for value in (self.latent_feedback, self.pineal_bridge, self.optical_bridge):
            if type(value) not in (int, float) or not math.isfinite(value) or not 0 <= value <= 1:
                raise ValueError("Invalid bridge")
        if type(self.latent_channel) is not bool or type(self.actuation) is not bool:
            raise ValueError("Invalid switches")
        if self.latent_channel and self.regime != "injected_control":
            raise ValueError("Latent evidence only allowed in explicit injected positive control")


def rates(regime):
    return RATES["low" if regime == "low" else "medium" if regime in ("medium", "injected_control") else "high"]


def bit(rng, truth, reliability):
    return truth if rng.random() < reliability else 1 - truth


class World:
    """Hidden Markov target and a separate conserved material-credit ledger."""
    def __init__(self, seed):
        self.rng = random.Random(seed)
        self.target = self.rng.randrange(2)
        self.reserve = 100
        self.visible = 0
        self.work = 0

    def advance(self):
        if self.rng.random() > PERSISTENCE:
            self.target = 1 - self.target
        return self.target

    def act(self, action):
        if action == 1 and self.reserve:
            self.reserve -= 1
            self.visible += 1
            self.work += 1
        elif action == 0 and self.visible:
            self.reserve += 1
            self.visible -= 1
            self.work += 1


class Sensors:
    """Independent random streams unless the documented shared artifact is injected."""
    def __init__(self, seed, regime, latent=False):
        self.rng = [random.Random(seed + 1013*j) for j in range(4)]
        self.regime, self.latent = regime, latent

    def observe(self, truth):
        r = rates(self.regime)
        sensory = bit(self.rng[0], truth, r[0])
        electrical = bit(self.rng[1], truth, r[1])
        optical = bit(self.rng[2], truth, r[2])
        if self.regime == "blind_shift":
            # Unannounced sign inversion AFTER calibration: out-of-domain failure control.
            electrical, optical = 1 - electrical, 1 - optical
        if self.regime == "shared_artifact":
            electrical = optical
        return {"sensory": sensory, "electrical": electrical, "optical": optical,
                "latent": bit(self.rng[3], truth, .83) if self.latent else None}


def calibrate(config, samples=1600):
    """Independent labelled simulation, never test targets or post-test fitting."""
    # The out-of-domain test deliberately calibrates before the shift.
    regime = "high" if config.regime == "blind_shift" else config.regime
    world = World(config.seed + 210001)
    sensors = Sensors(config.seed + 310001, regime, config.latent_channel)
    totals = {key: [2, 4] for key in CHANNELS}  # symmetric Beta(2,2) smoothing
    for _ in range(samples):
        target = world.advance()
        for key, observation in sensors.observe(target).items():
            if observation is not None:
                totals[key][0] += int(observation == target)
                totals[key][1] += 1
    return {key: clamp(hit/total, .02, .98) for key, (hit, total) in totals.items()
            if total > 4}


def logit(p):
    p = clamp(p, 1e-9, 1 - 1e-9)
    return math.log(p/(1-p))


def logistic(x):
    return 1/(1 + math.exp(-clamp(x, -35, 35)))


class FusionMemory:
    """One independent posterior per estimator; no ground-truth argument.

    Shared provenance is deduplicated. Episodic memory stores posterior and
    observation, not labels. Only the previous posterior is used as a prior.
    """
    def __init__(self, mode, reliability, regime):
        self.mode, self.reliability, self.regime = mode, reliability, regime
        self.posterior = .5
        self.episodes = deque(maxlen=32)

    def update(self, observation, embodied_gate=1.0):
        recurrent = self.mode in ("memory", "embodied")
        prior = (1-PERSISTENCE) + (2*PERSISTENCE-1)*self.posterior if recurrent else .5
        score = 0.
        seen = set()
        for key, value in observation.items():
            if value is None or (self.mode == "sensory" and key != "sensory"):
                continue
            source = "shared" if self.regime == "shared_artifact" and key in ("optical", "electrical") else key
            if self.mode in ("adaptive", "memory", "embodied") and source in seen:
                continue
            seen.add(source)
            reliability = .75 if self.mode == "naive" else self.reliability[key]
            score += (2*value-1)*logit(reliability)
        gate = embodied_gate if self.mode == "embodied" else 1.
        self.posterior = logistic(logit(prior) + gate*score)
        self.episodes.append((self.posterior, tuple(observation.items())))
        return self.posterior


def decision(p, threshold=.65):
    return 1 if p >= threshold else 0 if p <= 1-threshold else None


def score_records(rows, mode):
    probabilities = [row["forecasts"][mode] for row in rows]
    targets = [row["target"] for row in rows]
    decisions = [decision(p) for p in probabilities]
    chosen = [(d, y) for d, y in zip(decisions, targets, strict=True) if d is not None]
    return {
        "brier": mean((p-y)**2 for p, y in zip(probabilities, targets, strict=True)),
        "log_loss": -mean(math.log(clamp(p if y else 1-p, 1e-9, 1)) for p, y in zip(probabilities, targets, strict=True)),
        "accuracy": mean(int((p >= .5) == y) for p, y in zip(probabilities, targets, strict=True)),
        "coverage": len(chosen)/len(rows),
        "selective_accuracy": mean(int(d == y) for d, y in chosen) if chosen else None,
        "decision_cost": mean(.22 if d is None else float(d != y) for d, y in zip(decisions, targets, strict=True)),
    }


class IntegratedOrganism:
    """One master clock for environment, neural/endocrine context, lattice and memory.

    Tick order: observe → infer → stimulate organism → update latent lattice →
    act conservatively → record. Previous physiological state may temper the
    next likelihood; the hidden target is only available to the simulator/scorer.
    """
    def __init__(self, config=IntegrationConfig()):
        config.validate()
        self.c = config
        # Scenario validation bounds the initial physiology setup; a continuous
        # experiment may explicitly extend its clock without rebuilding anatomy.
        self.tick_budget = config.steps
        self.tension = TENSIONS[config.regime]
        duration = config.steps*config.dt
        anatomy = AggregateConfig(seed=config.seed, duration=duration, dt=config.dt,
                                  bodies=config.bodies, levels=config.levels, sublevels=config.sublevels,
                                  feedback=config.latent_feedback, pineal_bridge=config.pineal_bridge,
                                  optical_bridge=config.optical_bridge)
        # Endocrine context is an initial condition, not a hormone kinetics model.
        physiology = Scenario(seed=config.seed, duration=duration, dt=config.dt,
                              stress=self.tension, attention=1-.6*self.tension,
                              resource_input=1-.45*self.tension, hour=2,
                              night_light=.55*self.tension)
        self.aggregate = AggregateOrganism(anatomy, physiology)
        self.world = World(config.seed+410001)
        self.sensors = Sensors(config.seed+510001, config.regime, config.latent_channel)
        self.reliability = calibrate(config)
        self.phase = "low" if config.regime == "ramp" else config.regime
        self.phase_calibrations = {}
        self.endocrine_contexts = {}
        if config.regime == "ramp":
            for phase in ("low", "medium", "high"):
                self.phase_calibrations[phase] = calibrate(replace(config, regime=phase))
                profile = endocrine_profile(Config(hour=2, night_light=.55*TENSIONS[phase],
                                                    stress=TENSIONS[phase]))
                self.endocrine_contexts[phase] = profile[40]
            self.reliability = self.phase_calibrations["low"]
            self.sensors.regime = "low"
        self.estimators = {mode: FusionMemory(mode, self.reliability, config.regime) for mode in MODES}
        self.trace = []

    def _control_posterior(self, forecasts, observations):
        return forecasts["embodied"]

    def step(self):
        if len(self.trace) >= self.tick_budget:
            raise RuntimeError("Configured experiment already complete")
        if self.c.regime == "ramp":
            phase = ("low", "medium", "high")[min(2, 3*len(self.trace)//self.c.steps)]
            if phase != self.phase:
                self.phase = phase
                self.tension = TENSIONS[phase]
                self.sensors.regime = phase
                self.reliability = self.phase_calibrations[phase]
                for estimator in self.estimators.values():
                    estimator.reliability = self.reliability
                # Switch prescribed endocrine context. This is an accelerated
                # context intervention, not a prediction of hormone kinetics.
                self.aggregate.organism.hormones = self.endocrine_contexts[phase].copy()
                self.aggregate.organism.c = replace(self.aggregate.organism.c,
                     stress=self.tension, resource_input=1-.45*self.tension, night_light=.55*self.tension)
        target = self.world.advance()
        observations = self.sensors.observe(target)
        previous = self.aggregate.organism.trace[-1] if self.trace else {}
        # Bounded feedback from the organism's prior neural-metabolic state.
        # This experimental gate can hurt or improve performance, so it has an ablation.
        gate = clamp(.8 + .35*(previous.get("energy", .4)-.3)
                     + .25*previous.get("attention_access", 0), .6, 1.)
        forecasts = {name: model.update(observations, gate) for name, model in self.estimators.items()}
        p = self._control_posterior(forecasts, observations)
        confidence = 2*abs(p-.5)
        # No score/ground truth reaches the biological or latent subsystem.
        self.aggregate.organism.c = replace(self.aggregate.organism.c,
                                           attention=clamp(.2+.45*(1-self.tension)+.25*confidence))
        self.aggregate.step((2*observations["sensory"]-1)*(.35+.4*confidence),
                            reward=clamp(confidence-.5, -1, 1))
        act = decision(p)
        if self.c.actuation and act is not None:
            self.world.act(act)
        physiology = self.aggregate.organism.trace[-1]
        latent = self.aggregate.trace[-1]
        row = dict(t=physiology["t"], tension=self.tension, phase=self.phase, target=target, observations=observations,
                   forecasts=forecasts, gate=gate, action=act if self.c.actuation else None,
                   material_visible=self.world.visible, material_reserve=self.world.reserve,
                   neural=physiology["sensory_registration"], attention=physiology["attention_access"],
                   implicit_memory=physiology["implicit_state"], affect=physiology["affective_readout"],
                   energy=physiology["energy"], redox=physiology["redox"],
                   neural_optical=physiology["optical_observable"], autonomic=physiology["autonomic"],
                   groups=latent["groups"], latent_readout=latent["latent_readout"],
                   latent_feedback=latent["virtual_feedback"],
                   pineal_input=latent["pineal_input"], optical_input=latent["optical_input"])
        self.trace.append(row)
        return row

    def run(self):
        while len(self.trace) < self.c.steps:
            self.step()
        return self.summary()

    def summary(self):
        rows = self.trace
        return dict(version=VERSION, config=asdict(self.c), tension=self.tension,
                    state_count=self.aggregate.lattice.n, calibrated_reliability=self.reliability,
                    phase_calibrations=self.phase_calibrations,
                    metrics={mode: score_records(rows, mode) for mode in MODES} if rows else {},
                    energy_ledger=self.aggregate.organism.summary()["energy_ledger"],
                    material_ledger=dict(unit="virtual credits", reserve=self.world.reserve,
                                         visible=self.world.visible, work=self.world.work,
                                         residual=self.world.reserve+self.world.visible-100),
                    physiology=self.aggregate.organism.summary(), lattice=self.aggregate.lattice.labelled_groups(),
                    trace=rows[:], external_validation=False, subjective_experience_measure=None,
                    optical_sensor_is_synthetic=True, materialization_is_virtual_actuation=True)


def simulate(config=IntegrationConfig()):
    return IntegratedOrganism(config).run()


def benchmark(repeats=16):
    if type(repeats) is not int or not 1 <= repeats <= 100:
        raise ValueError("Invalid repeat count")
    tests, evaluations = [], []
    for ix in range(repeats):
        seed = 50923 + ix*719
        results = {regime: simulate(IntegrationConfig(seed=seed, regime=regime,
                    latent_channel=regime == "injected_control")) for regime in REGIMES}
        for regime, run in results.items():
            metrics = run["metrics"]
            evaluations.append(dict(seed=seed, regime=regime, metrics=metrics))
            checks = {
                "material_conservation": run["material_ledger"]["residual"] == 0,
                "neural_energy_conservation": abs(run["energy_ledger"]["residual"]) < 1e-8,
                "clocks_synchronized": abs(run["trace"][-1]["t"]-6) < 1e-8,
                "bounded_posteriors": all(0 <= p <= 1 for row in run["trace"] for p in row["forecasts"].values()),
                "latent_isolation": all(row["latent_feedback"] == row["pineal_input"] == row["optical_input"] == 0 for row in run["trace"]),
                "memory_vs_adaptive_brier": metrics["memory"]["brier"] < metrics["adaptive"]["brier"],
                "embodied_vs_memory_brier": metrics["embodied"]["brier"] < metrics["memory"]["brier"],
                "adaptive_vs_naive_brier": metrics["adaptive"]["brier"] < metrics["naive"]["brier"],
                "embodied_vs_sensory_cost": metrics["embodied"]["decision_cost"] < metrics["sensory"]["decision_cost"],
            }
            tests.extend(dict(seed=seed, regime=regime, criterion=k, met=v) for k,v in checks.items())
        low, high = results["low"], results["high"]
        enabled = simulate(IntegrationConfig(seed=seed, regime="medium",
                                             latent_feedback=.8, pineal_bridge=.7, optical_bridge=.7))
        control = results["medium"]
        tests.extend((
            dict(seed=seed, regime="bridge_intervention", criterion="same_hidden_targets",
                 met=[r["target"] for r in enabled["trace"]] == [r["target"] for r in control["trace"]]),
            dict(seed=seed, regime="bridge_intervention", criterion="synthetic_bridge_changes_lattice",
                 met=abs(enabled["trace"][-1]["latent_readout"]-control["trace"][-1]["latent_readout"]) > 1e-8),
            dict(seed=seed, regime="bridge_intervention", criterion="synthetic_bridge_changes_neural_state",
                 met=abs(enabled["trace"][-1]["neural"]-control["trace"][-1]["neural"]) > 1e-9),
            dict(seed=seed, regime="ramp", criterion="three_tension_phases",
                 met={r["phase"] for r in results["ramp"]["trace"]} == {"low", "medium", "high"}),
        ))
        tests.append(dict(seed=seed, regime="cross_regime", criterion="high_tension_increases_noradrenaline",
                          met=high["physiology"]["neurochemistry"]["noradrenaline"] > low["physiology"]["neurochemistry"]["noradrenaline"]))
    aggregates = {}
    for regime in REGIMES:
        group = [row["metrics"] for row in evaluations if row["regime"] == regime]
        aggregates[regime] = {mode: {key: mean(values) if (values := [m[mode][key] for m in group if m[mode][key] is not None]) else None
                                    for key in group[0][mode]} for mode in MODES}
    return dict(version=VERSION, seed_count=repeats, simulated_runs=len(evaluations),
                simulated_ticks=len(evaluations)*120, paired_bridge_runs=repeats,
                total_model_runs=len(evaluations)+repeats, criteria=len(tests),
                met=sum(row["met"] for row in tests), not_met=sum(not row["met"] for row in tests),
                metrics=aggregates, evaluations=evaluations, criteria_results=tests,
                external_validation=False, regime_descriptions={
                    "shared_artifact": "known electrical/optical duplicate",
                    "blind_shift": "unannounced sensor inversion after calibration",
                    "ramp": "low-medium-high scheduled tension with phase-specific prior calibration",
                    "injected_control": "artificial labelled latent channel, not anomalous communication"})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", action="store_true")
    parser.add_argument("--repeats", type=int, default=16)
    parser.add_argument("--regime", choices=REGIMES, default="medium")
    parser.add_argument("--seed", type=int, default=50923)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = benchmark(args.repeats) if args.benchmark else simulate(
        IntegrationConfig(seed=args.seed, regime=args.regime, latent_channel=args.regime == "injected_control"))
    encoded = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False)
    if args.output:
        args.output.write_text(encoded+"\n", encoding="utf-8")
    else:
        print(encoded)


if __name__ == "__main__":
    main()
