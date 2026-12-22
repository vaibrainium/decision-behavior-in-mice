import numpy as np
import pandas as pd

from scripts.ddm.fit_mouse_ddm import make_params, n_pulse_times, select
from scripts.ddm.power_lu_pulse_weight import FIGURE6_TRIAL_IDS, recombine


VARIANT = "L1U1V1Z0G1"


def synthetic_inputs():
    n_trials, n_frames = 7, 6
    rng = np.random.default_rng(4)
    noise = rng.normal(0, 0.1, (n_trials, n_frames)).astype(np.float32)
    signed = np.array([-0.36, 0.0, 0.18, -0.09, 0.09, -0.18, 0.36], dtype=np.float32)
    onset = np.linspace(0.1, 1.0, n_frames, dtype=np.float32)
    without = signed[:, None] * onset[None, :] + noise
    pulse = np.zeros_like(without)
    scheduled = np.array([0, 0, 1, -1, 2, -2, 3])
    pulse[scheduled != 0, 2:4] = np.sign(scheduled[scheduled != 0, None]) * 0.25
    signal = without + pulse - noise
    return {
        "frame_rate": np.array(6),
        "signal": signal.astype(np.float32),
        "noise": noise,
        "signed_coherence": signed,
        "sched_pulse_type": scheduled,
        "data_source": np.array(["uw"] * n_trials),
        "onset_response_uw": onset,
        "rt": np.linspace(0.3, 1.2, n_trials),
        "choice": np.array([0, 1, 1, 0, 1, 0, 1]),
        "condition": np.arange(n_trials),
    }


def test_power_winner_pulse_weight_parameters_are_matched_and_bounded():
    common = dict(variant=VARIANT, guess_model="fast_only", front_end="power")
    reference, _ = make_params(**common)
    shared, _ = make_params(**common, pulse_weight=True)
    timed, _ = make_params(**common, n_pulse_times=3)
    assert "noise_weight" not in reference
    assert shared["noise_weight"].lower_bound == 0
    assert shared["noise_weight"].upper_bound == 20
    assert {"noise_weight", "noise_weight_2", "noise_weight_3"} <= set(timed)
    assert set(shared) - {"noise_weight"} == set(reference)
    assert set(timed) - {"noise_weight", "noise_weight_2", "noise_weight_3"} == set(reference)


def test_motion_energy_channels_reconstruct_reference_and_do_not_change_controls():
    inputs = synthetic_inputs()
    rows = np.arange(len(inputs["rt"]))
    _, direct = select(inputs, rows)
    _, shared = select(inputs, rows, pulse_weight=True)
    _, timed = select(inputs, rows, pulse_times=3)
    assert np.allclose(recombine(shared, {"noise_weight": 1.0}), direct, atol=np.finfo(np.float32).eps, rtol=0)
    unit = {"noise_weight": 1.0, "noise_weight_2": 1.0, "noise_weight_3": 1.0}
    assert np.allclose(recombine(timed, unit), direct, atol=np.finfo(np.float32).eps, rtol=0)
    controls = inputs["sched_pulse_type"] == 0
    changed = {"noise_weight": 0.0, "noise_weight_2": 7.0, "noise_weight_3": 20.0}
    assert np.array_equal(recombine(timed, changed)[controls], direct[controls])


def test_timing_channels_share_direction_and_only_cover_available_groups():
    inputs = synthetic_inputs()
    rows = np.arange(len(inputs["rt"]))
    assert n_pulse_times(inputs, rows) == 3
    _, shared = select(inputs, rows, pulse_weight=True)
    _, timed = select(inputs, rows, pulse_times=3)
    pulse = shared[1]
    for stage, channel in enumerate(timed[1:], start=1):
        matching = np.abs(inputs["sched_pulse_type"]) == stage
        assert np.array_equal(channel[matching], pulse[matching])
        assert np.count_nonzero(channel[~matching]) == 0
        # Both signs at stages 1 and 2 occupy the same channel.
        if stage < 3:
            assert set(np.sign(inputs["sched_pulse_type"][matching])) == {-1, 1}


def test_tracked_figure6c_support_is_complete_and_unique():
    manifest = pd.read_csv(FIGURE6_TRIAL_IDS, dtype=str)
    assert len(manifest) == 23_229
    assert manifest.trial_id.nunique() == len(manifest)
    assert manifest.groupby("mouse").size().to_dict() == {
        "DBM12": 1320, "DBM13": 560, "DBM14": 639, "DBM15": 851,
        "DBM5": 2063, "DBM6": 2509, "PSUIM10": 425,
        "PSUIM5": 2184, "PSUIM6": 5843, "PSUIM7": 6835,
    }

