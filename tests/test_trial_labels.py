import pandas as pd

from scripts.ddm.trial_labels import scheduled_pulse


def test_scheduled_pulse_direction_time_and_no_change():
    trials = pd.DataFrame({
        "is_pulse_trial": [False, True, True, True, True, True],
        "signed_coherence": [18, 18, 18, 18, 100, -100],
        "pulse_coherence": [float("nan"), 100, -100, 100, 100, -100],
        "pulse_onset": [float("nan"), 0.10, 0.20, 0.40, 0.10, 0.40],
    })
    assert scheduled_pulse(trials).tolist() == [0, 1, -2, 3, 0, 0]
