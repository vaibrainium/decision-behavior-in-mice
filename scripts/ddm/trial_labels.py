"""Lightweight trial-label helpers shared by DDM inputs and paper figures.

This module deliberately depends only on NumPy/Pandas-compatible table access;
importing a behavioral figure must not load motion-energy or OpenCV libraries.
"""
import numpy as np


PULSE_BINS_S = [0.0, 0.16, 0.32, 0.48]


def scheduled_pulse(data):
    """Return sign(pulse coherence) x onset bin, or zero without a scheduled change."""
    has_pulse = data["is_pulse_trial"] & (data["pulse_coherence"] != data["signed_coherence"])
    onset_bin = np.digitize(data["pulse_onset"].fillna(-1), PULSE_BINS_S[1:]) + 1
    return np.where(
        has_pulse,
        onset_bin * np.sign(data["pulse_coherence"].fillna(0)),
        0,
    ).astype(int)
