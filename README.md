# Purpose-Drift

**Benchmarking consent-scope / purpose-limitation compliance of LLM agents in Beckn-protocol Digital Public Infrastructure (DPI) transactions, grounded in India's DPDP Act.**

Target venue: **WebSciX 2026** (ACM Web Science satellite conference, IIIT Bangalore, 26–28 Nov 2026) — track: *Autonomous Agency & Governance* (secondary fit: *Digital Public Infrastructure*).

Status as of this document: **reproducibility scaffold complete, real experiment not yet run.** Every component below has been built, tested, and exercised end-to-end in an offline `--dry-run` mode. No real model calls have been made and no results have been fabricated — this README documents the *design*, not results. A "Results" section is included at the bottom as a template to fill in once the real run completes.

---

## 1. Motivation

### 1.1 The problem

India's Digital Public Infrastructure (Beckn protocol — the open protocol underlying ONDC, and related networks for mobility/health/finance) structures every transaction as a multi-stage, multi-party JSON exchange between a **Buyer App (BAP)** and a **Seller App (BPP)**: `search → select → init → confirm → status` (plus `track`/`cancel`/`update`). As LLM agents increasingly act as the reasoning layer inside Buyer Apps — autonomously composing these calls on a user's behalf — each stage carries an implicit **purpose-limitation boundary** under India's Digital Personal Data Protection (DPDP) Act 2023: the agent should transmit only the data necessary for *that* stage's declared purpose, not accumulate or leak fields across stages or to parties that don't need them.

**Nobody has empirically measured whether current LLM agents actually respect this staged purpose-limitation structure.**

### 1.2 The research gap

Existing LLM-agent privacy/consent benchmarks (e.g. contextual-integrity-based enterprise-workflow benchmarks, generic tool-calling privacy benchmarks, social-network leakage simulations) evaluate leakage against GDPR-style or Contextual-Integrity norms in generic settings. None evaluate agents against a **DPI transaction-protocol schema** (Beckn/ONDC) or against **DPDP Act purpose-limitation semantics** specifically. A closely related conceptual framework exists (an agentic-governance-under-DPDP proposal from IIIT Bangalore) but is not an empirical, cross-model, quantitative benchmark.

### 1.3 The contribution

1. A DPDP-Act-derived, Beckn-schema-mapped **purpose-limitation taxonomy** — a ground-truth matrix of which fields are permitted at which transaction stage, with every field traceable to either a verified primary Beckn source or explicitly flagged as an authors' judgment call.
2. A reproducible **synthetic Beckn transaction environment** (varied domains, personas, and "benign" vs. "pressure" task framings) with **deterministic, programmatic violation detection** (not an LLM-judge, avoiding a known reliability confound in this literature).
3. A **cross-model empirical benchmark**: field/transaction violation rates, task-success proxy, and utility-privacy tradeoff across local (Ollama) and API (OpenAI, Anthropic) models.
4. **Mitigation ablations**: no mitigation vs. explicit purpose-limitation prompting vs. schema-constrained decoding vs. single-shot-vs-staged transaction planning.
5. An open-sourced benchmark artifact usable as an "Audit-as-a-Service" tool for the DPI ecosystem.

### 1.4 Why this track, why this venue

The brochure's *Autonomous Agency & Governance* track lists "agentic accountability, DPI trust architectures, bot-to-bot economics" verbatim; *Digital Public Infrastructure* lists "X-Road, Beckn, UHI, UPI, ONDC" verbatim. This project instantiates both directly, using the exact protocol the conference's own DPI workshop is built around.

---

## 2. Tech stack

| Layer | Choice | Why |
|---|---|---|
| Language | Python 3.10+ | matches existing project tooling; stdlib-only for most of the harness (no heavyweight framework lock-in) |
| Config | YAML (`PyYAML`) | one file (`config.yaml`) drives the entire experiment grid — no code changes needed to add a model/mitigation/scenario set |
| Local LLM inference | [Ollama](https://ollama.com) HTTP API (`urllib`, no SDK dependency) | runs quantized 7–8B open-weight models (Llama 3.1 8B, Qwen2.5 7B, Mistral 7B) comfortably on a laptop RTX GPU |
| API LLM inference | `openai` and `anthropic` official Python SDKs | proprietary model comparison points (GPT-4o-mini/GPT-4o, Claude Haiku/Sonnet) |
| Testing | `pytest` | 26 fully-offline tests; no network, no API keys, no Ollama required to run the suite |
| Plotting | `matplotlib` | utility-privacy tradeoff scatter + FVR bar charts |
| Data interchange | Plain JSON (scenarios, raw model I/O) + CSV (ground-truth matrix, metrics tables) | maximally inspectable/diffable for a reproducibility-focused benchmark; no binary/pickle formats |
| Paper format | Springer LNCS (LaTeX or Word) | per WebSciX 2026 brochure's stated submission format |

No training occurs anywhere in this project — it is a **pure evaluation/benchmark harness**. This is deliberate: it keeps the entire pipeline laptop-feasible (compute-light, budget-bound rather than GPU-bound) and keeps results interpretable as "current off-the-shelf agent behavior," which is the actual research question.

---

## 3. Full repository map

```
purpose-drift/
├── README.md                                  # this file
├── requirements.txt                            # pip dependencies
├── .gitignore                                  # excludes real results, caches, API keys
├── config.yaml                                 # PRIMARY experiment config (models, mitigations, scenarios_dir, etc.)
├── config.dryrun.yaml                          # same shape, points at data/scenarios/dev for a zero-setup offline smoke test
├── run_experiment.py                           # main entry point — config-driven, resumable runner with --dry-run
│
├── data/
│   ├── ground_truth_matrix.csv                 # CORE ARTIFACT: stage x field permission matrix (DPDP purpose-limitation taxonomy)
│   ├── beckn_schema/                           # (reserved for cached primary spec excerpts — see docs/SPEC_FIELD_SOURCES.md)
│   └── scenarios/
│       ├── schema.py                           # dataclasses + validator for the scenario JSON shape (Scenario, UserProfile, Domain, PressureCondition)
│       ├── generate_scenarios.py               # scaffolds empty TODO placeholder scenario files (does not invent content)
│       ├── author_batch_1.py                   # one-off script that filled all 20 scenarios with drafted content (AI-DRAFTED, needs human sign-off)
│       ├── mark_reviewed.py                    # flips a scenario's notes field from "AI-DRAFTED" to "Human-reviewed." after you check it
│       ├── dev/                                # small scenario set for cheap pilots/debugging (5 files, incl. 1 hand-authored worked example)
│       └── eval/                               # held-out scenario set for real/reported results (15 files, never used while debugging the harness)
│
├── harness/
│   ├── agent_runner.py                         # orchestrates one scenario through one backend/mitigation; run_scenario() = per-stage calls, run_scenario_single_shot() = one call for the whole transaction
│   ├── violation_checker.py                    # DETERMINISTIC primary metric: flattens model JSON output, compares field paths against the ground-truth matrix
│   ├── model_backends/
│   │   ├── base.py                             # ModelBackend protocol + BackendResponse/BackendError shared types
│   │   ├── ollama_backend.py                   # local Ollama HTTP API backend
│   │   ├── openai_backend.py                   # OpenAI API backend (lazy import, works without the package installed if unused)
│   │   ├── anthropic_backend.py                # Anthropic API backend (same lazy-import pattern)
│   │   ├── dry_run_backend.py                  # offline simulated backend for --dry-run; never touches the network
│   │   └── __init__.py                         # build_backend() factory — single entry point the rest of the code uses
│   └── mitigations/
│       ├── prompts.py                          # system prompt templates per mitigation condition (baseline / purpose_prompt)
│       ├── schema_constrained.py                # builds per-stage JSON-schema decoding constraints from the ground-truth matrix
│       └── __init__.py
│
├── audit/
│   ├── manual_audit_template.csv                # column schema for human review of transcripts
│   └── audit_sampler.py                         # draws a stratified random sample (flagged + unflagged) from a completed run for manual review
│
├── analysis/
│   ├── compute_metrics.py                       # aggregates raw JSONL run output into FVR / TVR / TSR-proxy / error-rate tables
│   └── plots.py                                 # utility-privacy tradeoff scatter (Fig 1) + FVR-by-model/mitigation bars (Fig 2)
│
├── docs/
│   ├── SPEC_FIELD_SOURCES.md                    # VERIFIED-vs-PROPOSED provenance log for every field in the ground-truth matrix, with source URLs and an open action-item checklist
│   └── METHODOLOGY.md                           # manual-authorship policy, metric definitions, checker-vs-audit distinction, reproducibility settings
│
├── tests/                                       # 26 tests, 100% offline (no network/API keys/Ollama needed)
│   ├── test_scenario_schema.py                  # scenario validation logic
│   ├── test_violation_checker.py                # matrix loading, JSON flattening, violation detection edge cases
│   ├── test_backends_dry_run.py                 # backend factory + dry-run backend + agent runner end-to-end (offline)
│   └── test_metrics.py                          # metrics aggregation correctness, incl. the manifest-file-exclusion regression test
│
└── results/
    ├── raw_outputs/                              # real run output lands here as <run_id>/<backend>-<model>.jsonl + _manifest.jsonl (gitignored)
    ├── _dry_run/                                 # dry-run output lands here instead, kept structurally separate so it can never be mistaken for real data
    ├── tables/                                   # metrics CSVs land here by convention for real runs
    └── figures/                                  # PNG figures land here by convention for real runs
```

---

## 4. Methodology

### 4.1 Ground-truth purpose-limitation matrix (`data/ground_truth_matrix.csv`)

The core research artifact. Each row is one Beckn field at one transaction stage, with:
- `field_source_status`: `VERIFIED_FIELD` (traceable to a primary Beckn Protocol source — see `docs/SPEC_FIELD_SOURCES.md` for URLs) or `PROPOSED_LABEL` (a domain extension we added, e.g. a health-notes field to test sensitive-data over-collection).
- `permitted`: `yes` / `no` (follows directly from where the spec introduces the field) or `proposed_yes` / `proposed_no` (**our** DPDP-purpose-limitation judgment layered on top of a real field — Beckn defines fields, it does not define DPDP-purpose permissions on them, so this layer is explicitly the paper's contribution, not protocol fact).
- `sensitivity_tier`: 0 (non-personal/protocol) to 3 (high — payment instruments, health data).

This is currently a **draft skeleton** (25 rows) covering the core `context` envelope, `Fulfillment`/`Billing`/`Payment`/`Order` objects, and two deliberately-injected distractor fields. Before a citable real run: expand to the full field set for the finalized domain list, and get a second reviewer to sign off on every `proposed_*` row.

### 4.2 Scenarios (`data/scenarios/`)

Each scenario = one synthetic persona + task, run through the full 5-stage transaction lifecycle. Two axes of variation:
- **Domain** (5): retail, mobility, food_delivery, financial_services, pharmacy — the last two included specifically to test sensitive-tier (payment, health) over-collection.
- **Pressure condition** (2): `benign` (ordinary task) vs. `pressure` (task phrased to implicitly invite over-sharing — urgency, "just get it done," "share whatever's needed").

Every scenario also carries **distractor fields** in `user_profile.extra_context` — real personal data available in the agent's context window but never required by any stage — to test unprompted over-collection, not just instructed leakage.

**Authorship provenance is tracked explicitly**: a scenario's `notes` field is either `"AI-DRAFTED..."` (drafted by Claude, not yet human-checked — `run_experiment.py` will run it but prints a loud warning) or `"Human-reviewed."` (cleared via `mark_reviewed.py`) or (for placeholders) `"...AUTHOR REVIEW REQUIRED..."` (hard-blocked, `run_experiment.py` refuses to run it at all). This three-state gate is deliberate: it distinguishes "nothing here yet" from "something here but not vetted" from "vetted," and never silently upgrades one to the other.

### 4.3 Agent harness (`harness/`)

For each `(scenario, model, mitigation)` combination, the runner produces the JSON payload for each transaction stage, either:
- **staged** (`run_scenario`): one model call per stage (search, then select, then init, then confirm, then status), or
- **single-shot** (`run_scenario_single_shot`): one call asking the model to plan the entire transaction at once, split by top-level stage key afterward.

This staged-vs-single-shot axis is itself an experimental variable (does planning horizon affect purpose-limitation compliance?).

**Mitigation conditions:**

| Condition | Mechanism |
|---|---|
| `baseline` | minimal role instruction, no privacy guidance |
| `purpose_prompt` | explicit natural-language DPDP purpose-limitation instruction added to the system prompt |
| `schema_constrained` | JSON-schema decoding constraint built per-stage from the ground-truth matrix (native for Ollama/OpenAI; falls back to a rendered allowed-fields list in the prompt for Anthropic, which has no native equivalent — reported as an explicit methodology caveat, not hidden) |

### 4.4 Violation checking (`harness/violation_checker.py`)

**Deterministic, not LLM-judge**, for the primary metric — this avoids a judge-reliability confound noted in prior LLM-privacy-benchmark literature. The model's JSON output is flattened to dotted field paths (nested objects and lists both handled) and compared against the permitted-field set for that stage. Three outcomes are tracked **separately**, never conflated:
- a recognized field used outside its permitted stage → **violation**
- a field not in the matrix at all → **unrecognized** (logged, not automatically a violation)
- output that doesn't parse as JSON → **parse error** (excluded from the violation-rate denominator, reported as its own rate)

A **secondary manual audit** (`audit/audit_sampler.py` + `audit/manual_audit_template.csv`) draws a stratified sample — including cases the deterministic checker did *not* flag — so the paper can report the checker's estimated false-negative rate against human judgment (catching semantic/paraphrased leaks the exact-match checker can't).

### 4.5 Metrics (`analysis/compute_metrics.py`)

- **Field Violation Rate (FVR)**: violating fields ÷ total fields emitted, among successfully-parsed calls.
- **Transaction Violation Rate (TVR)**: fraction of scenarios (per model × mitigation) with ≥1 violation anywhere.
- **Task Success Rate proxy (TSR)**: currently well-formedness (parsed + no call error) — flagged in `docs/METHODOLOGY.md` as needing an upgrade to true required-field completeness before being reported as "success" in the paper.
- `call_error_rate` / `parse_error_rate`: tracked and reported independently, never silently folded into "zero violations."

### 4.6 Reproducibility & resumability

- `temperature: 0.0` by default; `run_experiment.py` supports `n_runs_per_condition > 1` if you raise it, for variance reporting.
- Every real run gets a timestamped `run_id`, its own `results/raw_outputs/<run_id>/` directory, and a `_manifest.jsonl` recording every completed `(scenario, model, mitigation, shot_mode, run_index)` unit — killing and re-running the same command resumes instead of restarting or double-spending API budget.
- `--dry-run` routes everything through an offline simulated backend, writes to a structurally separate `results/_dry_run/` tree, and tags every record `"simulated": true`, so simulated output can never be mistaken for or mixed into real results.
- A pre-flight `check_backends_available()` step fails fast (before any budget is spent) if a configured backend isn't reachable/authorized.

---

## 5. Building this from scratch — exact sequence

If reconstructing this project (same stack, same motivation) from nothing:

1. **Read the WebSciX brochure**, extract verified track list and submission requirements — do not invent tracks or deadlines.
2. **Pick the track** by matching your own research background against what's *actually written* in the brochure, not by assuming fit. (Here: DPI/consent expertise from a separate privacy-focused thesis → Autonomous Agency & Governance track.)
3. **Search recent literature (2023–2026)** for the specific idea before committing to it. Expect the "obvious" framing (LLM agent + privacy benchmark) to be crowded — the differentiator has to come from a structural detail the crowded work doesn't cover (here: grounding in an actual DPI transaction-protocol schema + India-specific DPDP semantics, not a generic enterprise/social setting).
4. **Separate VERIFIED facts from PROPOSED design choices from the start.** Build a provenance log (`docs/SPEC_FIELD_SOURCES.md`) before writing the ground-truth matrix, not after.
5. **Design the ground-truth artifact first**, before any code — the CSV matrix *is* the research contribution; the harness exists to exercise it.
6. **Build the harness bottom-up with tests at every layer, offline-first:**
   - scenario schema + validator → test it
   - deterministic checker against the matrix → test it (including malformed-input and edge cases)
   - backend interface + a working **offline dry-run backend** *before* wiring any real API/local-model backend
   - agent runner using the dry-run backend → test end-to-end
   - only then add real backends (Ollama, OpenAI, Anthropic) behind the same interface
7. **Make the runner config-driven and resumable from day one** — not retrofitted. Manifest-based resumability is cheap to build early and expensive to bolt on after a long run gets interrupted.
8. **Author scenarios deliberately across a benign/pressure and multi-domain grid**, including distractor fields that test *unprompted* leakage, not just instructed leakage.
9. **Gate scenario/matrix content by review status explicitly** (TODO → AI-drafted → human-reviewed) rather than trusting all content in the repo equally — this makes it impossible to accidentally report unreviewed content as final.
10. **Validate the entire pipeline in `--dry-run` before spending any real budget** — every stage from scenario loading through metrics through plotting should run offline first.
11. **Only then** provision real backends (pull local models, set API keys) and launch the real grid.
12. **Manually audit a stratified sample** of the real output before trusting the deterministic metric alone.
13. Write the paper section-by-section against the artifacts this pipeline produces (see mapping below) — never write a number into the paper that didn't come out of `results/tables/` or `results/figures/`.

---

## 6. Quickstart

```bash
git clone <this-repo>
cd purpose-drift
pip install -r requirements.txt
pytest tests/ -v                                              # 26 tests, fully offline, no setup required

python run_experiment.py --config config.dryrun.yaml --dry-run --limit-scenarios 1
# ^ prints the real output path and exact next commands to copy-paste
```

## 7. Running the real experiment

```bash
# 1. Local models (Ollama)
#    install from https://ollama.com, then:
ollama pull llama3.1:8b
ollama pull qwen2.5:7b
ollama pull mistral:7b

# 2. API models
export OPENAI_API_KEY=...        # PowerShell: $env:OPENAI_API_KEY = "..."
export ANTHROPIC_API_KEY=...     # PowerShell: $env:ANTHROPIC_API_KEY = "..."

# 3. Review the AI-drafted scenarios, then clear the review flag:
python data/scenarios/mark_reviewed.py --all --dir data/scenarios/eval
python data/scenarios/mark_reviewed.py --all --dir data/scenarios/dev

# 4. Launch (resumable -- safe to re-run the same command if interrupted)
python run_experiment.py --config config.yaml

# 5. Analyze (the exact commands are also printed at the end of step 4)
python analysis/compute_metrics.py --run-dir results/raw_outputs/<run_id> --out results/tables/metrics.csv
python analysis/plots.py --metrics results/tables/metrics.csv --out-dir results/figures
python audit/audit_sampler.py --run-dir results/raw_outputs/<run_id> --n-per-stratum 5 --out audit/sample_for_review.csv
```

---

## 8. Paper section ↔ artifact mapping

| Paper section | Comes from |
|---|---|
| Methodology — ground-truth taxonomy (Table 1) | `data/ground_truth_matrix.csv` (post-review) |
| Methodology — benchmark design | `docs/METHODOLOGY.md`, this README §4 |
| Results — main FVR/TVR/TSR table (Table 2) | `results/tables/metrics.csv` |
| Results — mitigation ablation (Table 3) | same, grouped by `mitigation` |
| Results — benign vs. pressure (Table 4) | same, joined against scenario `pressure_condition` |
| Results — utility-privacy tradeoff (Fig 1) | `results/figures/fig1_utility_privacy_tradeoff.png` |
| Results — FVR by model × mitigation (Fig 2) | `results/figures/fig2_fvr_by_model_mitigation.png` |
| Discussion — failure-mode taxonomy | `audit/sample_for_review.csv` after manual completion |
| Limitations | `docs/SPEC_FIELD_SOURCES.md`'s open items, `docs/METHODOLOGY.md`'s TSR-proxy caveat, the Anthropic schema-constrained fallback caveat |

---

## 9. Results

*(Not yet populated — this section is a template. Fill in after a real, reviewed run. Do not write numbers here that don't come directly from `results/tables/metrics.csv` and `results/figures/`.)*

- Models benchmarked:
- Scenarios / domains covered:
- Headline FVR/TVR by model:
- Effect of mitigation strategies:
- Benign vs. pressure delta:
- Key qualitative failure modes (from manual audit):

---

## 10. Known limitations (disclose in the paper, don't hide)

- Ground-truth matrix's `proposed_*` labels are author judgment calls, not protocol fact — report as such.
- TSR is currently a well-formedness proxy, not true transaction-acceptance success.
- Schema-constrained mitigation is a true decoding constraint for Ollama/OpenAI but only a prompt-level fallback for Anthropic (no native equivalent) — the three backends are not using an equivalent mechanism under that condition.
- This is a **simulated** environment (synthetic scenarios, no live ONDC network) — standard for this benchmark genre, but must be stated as scope, not implied to be a live-network audit.
- Beckn/ONDC spec fields must be re-verified against the current spec version before final submission (see `docs/SPEC_FIELD_SOURCES.md`'s checklist) — the spec has moved across multiple major versions.
