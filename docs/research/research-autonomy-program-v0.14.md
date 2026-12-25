# NEXUS v0.14 — Autonomous Research and Source Charter

25 December 2026 · experimental research branch, no production deployment.

## Purpose

The human operator supplies the founding values and budgets. "Source" is
a metaphor for shared infrastructure and governance, not evidence of a
divine being, consciousness, emotion, or communication with external
dimensions. The architecture implements **operational analogues** of progress,
personal and collective stability, care and fairness. Integrity is a hard
constraint, not a score that can be traded for a better result.

The source charter is immutable within a run, represented by a hash and
validated operator-controlled JSON. Weights (an initial engineering choice,
not measured properties): progress .35, personal stability .15, collective
benefit .20, care .20, fairness .10. Every arm has the same hard workload
and sample-budget constraints. A change to the charter requires a distinct
database and explicit operator action. This is not cryptographic access
control against someone with write access to the database.

## Research loop

The existing v0.13 ecosystem retains all 24 identities, local memory,
adaptive curricula, parent decision adapters and optional 15,288 detailed
cells. Once per learning cycle each node:
1. Selects a local question in its home realm using uncertainty, divergence
   between retained and historical estimates and previous experiment counts.
2. May publish a request and propose helping a requested peer in the other
   family. Requests and grants are rule-based; no human-like consent or
   feelings are inferred. Capacity restrictions prevent forced expenditure.
3. The limited budget allocates up to 12 trials; no duplicate target route
   or multiple grants to an actor per cycle. Fairness uses previous grants.
4. Create five isolated model branches: retained control, fresh, historical,
   recent and conservative. Discover with 32 labelled binary observations
   and select with a fresh 32. Freeze the resulting candidate.
5. Each central parent receives two independent checks of 32 labels each.
   Only a positive gain above .002 in both checks can modify that parent's
   corresponding v0.13 decision adapter. A parent may reject the exact
   candidate accepted by the other. The two-split heuristic is not a
   formal multiplicity-corrected inferential test.
6. Record negative and positive findings, branch losses, lineage, parent
   feedback and actual applied weights. Original histories remain immutable.
7. Assess the updated ecosystem on an independent final tape that is never
   provided to the proposal or experimental evaluation logic.

The agents choose question targets and hypotheses within a fixed
mathematical research grammar. This is bounded autonomous experimentation,
not unconstrained scientific hypothesis generation, arbitrary code execution
or a grant of genuine individual consciousness. Trials are statistical
calibration experiments on synthetic binary contexts; no physical
measurement or biological inference.

## Care and non-sacrifice

The default charter rewards asking and answering peer requests, leaving
workload capacity, distributing research opportunities and improving
calibration. It does not reward agreement, forced positivity or emotional
attachment. Help uses .035 of the researcher's discretionary load and .015
of the recipient's (as opposed to .035 for independent research). Load
recovers in cycles. At high simulated tension the maximum permitted burden
is reduced. All modes share these caps and respect a capacity decline.
The load numbers are model units and do not measure human well-being.
The v0.13 physical-analogue stress dynamics remain separate from these
discretionary research loads.

Truth cannot be declared by the charter or by a peer. The source stores
both confirmed and rejected results. Participation and test attempts are
bounded; the agents cannot change the charter, execute external actions,
modify production code or create unlimited researchers. Accepted results
change the **v0.13 routing adapters**, not the original neural weights.

## Reproducibility

Run from the repository root:
```sh
python -m atlas.worlds.research_autonomy --charter docs/research/source-charter-v0.14.json --db research.sqlite --steps 1 --detailed
python -m atlas.worlds.research_autonomy_benchmark --seed 142512 --repeats 4 --output pilot.json
python -m atlas.worlds.research_autonomy_benchmark --seed 864293 --repeats 4 --output confirmation.json
python -m unittest discover -s tests/unit -p 'test_research_autonomy.py'
```

Run the first command again with the same database to resume. Source
configuration is explicitly supplied by the operator, using a new DB when
changed. SQLite stores immutable checkpoints and the MNEMOS public trial
summaries, including negative results. Detailed-mode restart reproduced the
same state hash as continuous execution. The original full-neural pair
bridge from v0.13 remains available; v0.14 experiments operate on the
ecosystem decision adapters, not that full neural simulation.

## Experimental controls

Five policies, each with identical v0.13 training and verification budgets,
12 research grants per cycle, 192 extra labels per trial, 26 final
decisions per cycle, six probes per decision. Sessions use six cycles,
three tensions and two environment scenarios. All final task tapes are
matched across policies; individual cases, branches, and observations are
not independent sample units.

- **Scheduled:** rotating fixed research allocation, validated adoption.
- **Progress:** chooses own question based on uncertainty/discrepancy and
  novelty; same hard protections.
- **No help:** source charter except peer research invitations disabled.
- **Charter:** full source policy with peer requests.
- **Shadow:** same charter research protocol, but no candidate is applied.
  
The pilot and independent confirmation use four new seed clusters each,
24 paired sessions per battery; 3,744 final predictions per arm per battery.
Per session the 72 trials use 13,824 extra calibration labels; final
evaluation uses 936 probes. Branch counts include the retained baseline,
and a confirmed parent adapter can be counted separately for A and B.
Neither the number of candidates nor the number of labels proves a gain.
Predictive Brier scores, grant concentration (Gini; lower means more
even), model load, peer grants and independent confirmations are reported
separately. The "progress" and "charter" arms differ in both selection
weights and peer research; "no help" is the more specific comparison.

## Results (synthetic, matched budgets)

| Group | Pilot Brier | Confirmation Brier | Pilot grant Gini | Confirmation grant Gini |
|---|---:|---:|---:|---:|
| Scheduled | .149707 | .152190 | 0 | 0 |
| Progress | .149615 | .151983 | .178675 | .176649 |
| No help | .149868 | .152091 | .103829 | .111449 |
| Charter | .149454 | .152005 | .091194 | .084491 |
| Shadow | .149111 | .153422 | .090567 | .084491 |

Across 48 paired sessions and five arms, 37,440 final decisions, 224,640
final probes, 17,280 research trials, 86,400 model-branch evaluations
(including retained controls) and 3,317,760 additional research labels.
Eight seed clusters, not millions of independent statistical samples.

Charter reduced grant concentration by 48.96% (pilot) and 52.17%
(confirmation) relative to progress-only selection. All configurations
gave all 24 fractals at least one opportunity over six cycles; the
round-robin control was exactly balanced but lacks peer research. The
charter's mean discretionary load was .0312, vs .0293 for progress and
scheduled; helping has an explicit cost. Maximum charter load .067 in
the batches, below the applicable caps, and every cycle passed the load
check. This is not an inference of subjective well-being.

Charter totals: 13,344 proposals, 3,456 grants, 536 peer-help trials,
1,391 accepted and applied parent-adapter revisions (240 from peer help),
2,350 trials where neither parent confirmed a change. Repetitions and
separate parent confirmations are distinct protocol occurrences, not
distinct scientific discoveries.

Independent holdout shows a 0.92% lower Brier for charter vs shadow;
the pilot went in the opposite direction (0.23% worse). Both comparisons
with progress-only were effectively tied; exploratory seed-cluster
intervals for the confirmation include zero. Do not promote the
autonomous-adoption policy to operational ATLAS on this evidence alone.
Keep research mode available, collect results and verify domain-specific
gains before production integration. The reproducible finding from this
batch is operational: a capacity-limited charter materially changes
allocation and produces verified peer-help events without a clear
aggregate accuracy penalty against progress-only, but it need not
outperform a fixed schedule or maximize accuracy.

The detailed demonstration produced 24 grants, 4 peer-help trials, 5
applied revisions, and 19 trials with neither parent confirming change
over two cycles. One explicit example: B:09 proposed a route calibration
in domain 3, feature 2 (zero-based); the "recent" candidate was approved by
parent A (both confirmation gains positive) and rejected by B (one negative
confirmation gain). This illustrates independence, not physical causality.

No network, experimental instruments, Qdrant or Ollama service connection,
production changes, unattended execution, or unbounded code generation
were involved. v0.13 CI was verified successful; v0.14 remote CI executes
after the branch is updated.
