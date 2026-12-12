import numpy as np

from scripts.ddm.fit_mouse_ddm import make_params, select
from src.ddm.simulator import front_end_numpy
from scripts.ddm.pulse_joint_signatures import (
    NOMINAL_NONLINEAR_FAMILIES,
    NOMINAL_NONLINEAR_PULSE_FAMILIES,
    NOMINAL_PULSE_WEIGHT_FAMILIES,
    OPTIONS,
    model_path,
)


VARIANT = "L1U1V1Z0G1"
NO_SV_VARIANT = "L1U1V0Z0G1"


def test_nominal_power_leak_urgency_is_supported_and_nests_linear_parent():
    free, fixed = make_params(
        VARIANT,
        guess_model="fast_only",
        front_end="power",
        nominal_input=True,
        nominal_matched=True,
    )
    assert {"leak_rate", "time_constant", "sv", "fe_gamma", "drift_offset"} <= set(free)
    assert "urgency_ref" not in fixed  # ordinary urgency, not UGM
    x = np.array([[-1.0, -0.36, 0.0, 0.36, 1.0]], dtype=np.float32)
    assert np.allclose(front_end_numpy(x, {"fe_gamma": 1.0}), x)


def test_nominal_normalization_leak_urgency_is_supported_and_nests_linear_parent():
    free, fixed = make_params(
        VARIANT,
        guess_model="fast_only",
        front_end="norm",
        nominal_input=True,
        nominal_matched=True,
    )
    assert {"leak_rate", "time_constant", "sv", "fe_beta", "fe_tau", "drift_offset"} <= set(free)
    assert "urgency_ref" not in fixed  # ordinary urgency, not UGM
    x = np.array([[-1.0, -0.36, 0.0, 0.36, 1.0]], dtype=np.float32)
    assert np.allclose(front_end_numpy(x, {"fe_beta": 0.0, "fe_tau": 0.1}), x)


def test_nominal_nonlinear_leak_urgency_without_drift_variability_is_supported():
    for front_end, expected in (("power", {"fe_gamma"}), ("norm", {"fe_beta", "fe_tau"})):
        free, fixed = make_params(
            NO_SV_VARIANT,
            guess_model="fast_only",
            front_end=front_end,
            nominal_input=True,
            nominal_matched=True,
        )
        assert {"leak_rate", "time_constant", "drift_offset"} | expected <= set(free)
        assert "sv" not in free and fixed["sv"].value == 0.0
        assert "urgency_ref" not in fixed


def test_nominal_nonlinear_families_are_opt_in_and_resolve_expected_paths():
    families = {**NOMINAL_NONLINEAR_FAMILIES, **NOMINAL_NONLINEAR_PULSE_FAMILIES}
    assert len(families) == 8
    for family, (folder, variant) in families.items():
        opt = OPTIONS[family]
        assert opt["nominal_input"] and opt["nominal_matched"]
        assert opt["front_end"] in {"power", "norm"}
        mouse = "DBM12"
        split = "pulse" if family.startswith("pulse_") else "all"
        assert model_path(family)(mouse).name == f"{mouse}_{variant}_{split}.pkl"
        assert model_path(family)(mouse).parent.name == folder


def test_nominal_pulse_weights_are_supported_and_nested_at_one():
    common = dict(
        variant=NO_SV_VARIANT,
        guess_model="fast_only",
        front_end="norm",
        nominal_input=True,
        nominal_matched=True,
    )
    shared, _ = make_params(**common, pulse_weight=True)
    timed, _ = make_params(**common, n_pulse_times=3)
    assert "noise_weight" in shared
    assert {"noise_weight", "noise_weight_2", "noise_weight_3"} <= set(timed)
    try:
        make_params(**common, pulse_weight=True, n_pulse_times=3)
    except ValueError as exc:
        assert "replace" in str(exc)
    else:
        raise AssertionError("shared and onset-specific pulse weights must be mutually exclusive")


def test_nominal_pulse_channels_reconstruct_the_logged_sequence_at_unit_weights():
    n_trials, n_frames, frame_rate = 4, 5, 10
    inputs = {
        "frame_rate": np.array(frame_rate),
        "signal": np.zeros((n_trials, n_frames), dtype=np.float32),
        "signed_coherence": np.array([0.2, -0.3, 0.4, -0.5], dtype=np.float32),
        "sched_pulse_type": np.array([0, 1, -2, 3]),
        "pulse_onset_frame0": np.array([0, 1, 1, 1]),
        "pulse_n_frames": np.array([0, 2, 2, 2]),
        "pulse_coherence": np.array([0.0, -1.0, 0.8, 1.0], dtype=np.float32),
        "rt": np.ones(n_trials),
        "choice": np.array([0, 1, 0, 1]),
        "condition": np.arange(n_trials),
    }
    rows = np.arange(n_trials)
    _, direct = select(inputs, rows, nominal=True)
    _, shared = select(inputs, rows, nominal=True, pulse_weight=True)
    _, timed = select(inputs, rows, nominal=True, pulse_times=3)
    assert np.allclose(shared[0] + shared[1], direct)
    assert np.allclose(timed[0] + sum(timed[1:]), direct)
    component = direct - shared[0]
    for stage, channel in enumerate(timed[1:], start=1):
        matching = np.abs(inputs["sched_pulse_type"]) == stage
        assert np.allclose(channel[matching], component[matching])
        assert np.allclose(channel[~matching], 0.0)


def test_nominal_pulse_weight_families_are_opt_in_joint_fits():
    assert set(NOMINAL_PULSE_WEIGHT_FAMILIES) == {
        "nominal_norm_leak_urgency_no_sv_pw_shared",
        "nominal_norm_leak_urgency_no_sv_pw_per_time",
    }
    for family, (folder, variant) in NOMINAL_PULSE_WEIGHT_FAMILIES.items():
        assert variant == NO_SV_VARIANT
        assert OPTIONS[family] == {"nominal_input": True, "nominal_matched": True, "front_end": "norm"}
        path = model_path(family)("DBM12")
        assert path.parent.name == folder and path.name.endswith("_all.pkl")
