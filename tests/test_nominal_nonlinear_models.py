import numpy as np

from scripts.ddm.fit_mouse_ddm import make_params
from src.ddm.simulator import front_end_numpy
from scripts.ddm.pulse_joint_signatures import (
    NOMINAL_NONLINEAR_FAMILIES,
    NOMINAL_NONLINEAR_PULSE_FAMILIES,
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
