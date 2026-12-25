"""Audit Comment 2 simulations and count task-defined full-coherence errors."""

import argparse
import gzip
import json
from pathlib import Path
import pickle

import numpy as np
import pandas as pd

from scripts.ddm import fast_error_analysis as fast

OBSERVED = Path("dissemination/fast_error_2026-12-22/v001/observed_trial_inventory.csv")
SIMULATIONS = fast.DDM / "fast_error_sim_2026-12-22_v1"
TARGETS = fast.PROCESSED / "valid_data.csv"


class ProductionUnpickler(pickle.Unpickler):
    """Map NumPy 2 private module names onto this environment's NumPy 1 names."""

    def find_class(self, module, name):
        if module.startswith("numpy._core"):
            module = module.replace("numpy._core", "numpy.core", 1)
        return super().find_class(module, name)


def load_bundle(path):
    try:
        return pd.read_pickle(path)
    except ModuleNotFoundError as exc:
        if not (exc.name or "").startswith("numpy._core"):
            raise
        with gzip.open(path, "rb") as stream:
            return ProductionUnpickler(stream).load()


def rates(table):
    table = table.copy()
    table["observed_error_rate"] = table.observed_errors / table.observed_responses
    table["simulated_error_rate"] = table.simulated_errors / table.simulated_responses
    table["guess_fraction_of_simulated_errors"] = table.simulated_guess_errors / table.simulated_errors
    return table


def run(output, simulations):
    observed = pd.read_csv(OBSERVED).set_index("trial_id", verify_integrity=True)
    settings = json.loads(OBSERVED.with_name("observed_settings.json").read_text())
    assert len(observed) == 14014 and observed.rt_s.between(.3, 5).all()
    assert fast.ids_hash(observed.index) == settings["sorted_trial_ids_sha256"]
    raw = pd.read_csv(TARGETS, usecols=["agg_code", "target", "signed_coherence", "outcome"])
    raw = raw.set_index("agg_code", verify_integrity=True).loc[observed.index]
    assert raw.target.isin([-1, 1]).all()
    observed["target_right"] = raw.target.gt(0).astype(int)
    observed["baseline_pct"] = raw.signed_coherence
    observed["error"] = observed.choice.ne(observed.target_right)
    np.testing.assert_array_equal(~observed.error, raw.outcome.astype(bool))
    full = observed[observed.baseline_pct.abs().eq(100)]
    assert (len(full), full.error.sum()) == (4529, 622)
    input_hashes = {key: fast.sha256(path) for key, path in [
        ("figure3_input", fast.FIGURE3_INPUT), ("joint_input", fast.JOINT_INPUT)]}
    provenance = []
    counts, totals = [], []
    mice = sorted(observed.mouse.unique())
    for i, mouse in enumerate(mice):
        obs = observed[observed.mouse.eq(mouse)]
        fit = fast.WINNING_FITS / f"{mouse}_{fast.WINNING_VARIANT}_all.pkl"
        stem = simulations / fit.stem
        meta_path = stem.with_suffix(".json")
        bundle = stem.with_suffix(".pkl.gz")
        meta = json.loads(meta_path.read_text())
        expected = dict(mouse=mouse, variant=fast.WINNING_VARIANT, fit_sha256=fast.sha256(fit),
                        n_reps_per_scenario=fast.DEFAULT_SIM_REPS, response_window_s=[.3, 5.],
                        mouse_seed=fast.SIMULATION_SEED + i * 10000, batch_reps=fast.SIM_BATCH_REPS,
                        sorted_control_trial_ids_sha256=fast.ids_hash(obs.index))
        expected.update({f"{key}_sha256": value for key, value in input_hashes.items()})
        for key, value in expected.items():
            assert meta[key] == value, (bundle, key, meta[key], value)
        sim = load_bundle(bundle)
        assert len(sim) == meta["output_rows"]
        sim = sim[sim.scenario.eq("fitted")].copy()
        reps = meta["n_reps_per_scenario"]
        assert set(sim.rep) == set(range(reps))
        assert set(sim.trial_id) == set(obs.index)
        assert len(sim) == reps * len(obs) and not sim.duplicated(["rep", "trial_id"]).any()
        assert sim.mouse.eq(mouse).all() and sim.variant.eq(fast.WINNING_VARIANT).all()
        assert sim.response_component.isin(["evidence", "guess", "lapse"]).all()
        responded = sim.choice.ge(0) & sim.rt.between(.3, 5.)
        np.testing.assert_array_equal(responded, sim.responded)
        guess = sim.response_component.eq("guess")
        lapse = sim.response_component.eq("lapse")
        sim = sim.assign(error=sim.choice.ne(sim.trial_id.map(obs.target_right)),
                         baseline_pct=sim.trial_id.map(obs.baseline_pct))
        full_error = responded & sim.error & sim.baseline_pct.abs().eq(100)
        totals.append(dict(mouse=mouse, repetitions=reps, all_simulated_draws=len(sim),
                           all_guesses=guess.sum(), all_guess_responses=(guess & responded).sum(),
                           all_lapses=lapse.sum(), full_coherence_guess_errors=(full_error & guess).sum()))
        for sign in (-100, 100):
            d = obs[obs.baseline_pct.eq(sign)]
            selected = responded & sim.baseline_pct.eq(sign)
            errors = selected & sim.error
            counts.append(dict(mouse=mouse, programmed_baseline_pct=sign, repetitions=reps,
                               observed_responses=len(d), observed_errors=d.error.sum(),
                               simulated_draws=sim.baseline_pct.eq(sign).sum(),
                               simulated_responses=selected.sum(), simulated_errors=errors.sum(),
                               simulated_guess_errors=(errors & guess).sum(),
                               simulated_lapse_errors=(errors & lapse).sum(),
                               simulated_evidence_errors=(errors & ~(guess | lapse)).sum()))
        provenance.append({**meta, "bundle": str(bundle), "bundle_sha256": fast.sha256(bundle)})
    counts = pd.DataFrame(counts)
    count_cols = [key for key in counts if key.startswith(("observed_", "simulated_"))]
    mouse_counts = counts.groupby("mouse", as_index=False)[count_cols].sum().assign(repetitions=fast.DEFAULT_SIM_REPS)
    for name, table in [("full_coherence_by_direction", counts), ("full_coherence_by_mouse", mouse_counts)]:
        table = rates(table)
        for col in count_cols:
            if col.startswith("simulated_"):
                table[f"expected_{col}_per_run"] = table[col] / table.repetitions
        table.to_csv(output / f"{name}.csv", index=False)
    totals = pd.DataFrame(totals)
    totals["fraction_of_all_guesses_on_full_coherence_errors"] = totals.full_coherence_guess_errors / totals.all_guesses
    totals["fraction_of_responded_guesses_on_full_coherence_errors"] = totals.full_coherence_guess_errors / totals.all_guess_responses
    totals.to_csv(output / "all_guess_denominators_by_mouse.csv", index=False)
    means = rates(mouse_counts)[["observed_error_rate", "simulated_error_rate", "guess_fraction_of_simulated_errors"]].mean()
    means = pd.concat([means, totals.filter(like="fraction_of_").mean()])
    pd.DataFrame({"equal_mouse_mean": means}).to_csv(output / "guess_equal_mouse_summary.csv")
    (output / "guess_provenance.json").write_text(json.dumps({
        "git_commit": fast.git_commit(), "inventory": str(OBSERVED), "targets": str(TARGETS),
        "target_sha256": fast.sha256(TARGETS), "bundles": provenance,
        "definition": "Rate denominators pool signed directions within mouse, then average mice equally. All guesses include labels on censored outcomes. Responded guesses are also reported.",
    }, indent=2) + "\n")
    print(means.to_string())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--simulations", type=Path, default=SIMULATIONS)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    if any(args.output.iterdir()):
        parser.error("output directory is not empty")
    run(args.output, args.simulations)
