import numpy as np

from scripts.ddm.fit_mouse_ddm import make_params
from src.ddm.simulator import front_end_numpy


VARIANT = "L1U1V1Z0G1"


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
