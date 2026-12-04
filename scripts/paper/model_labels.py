"""Canonical presentation labels for control-model families.

Saved fit products use historical identifiers (``C``, ``E``, ``ES``,
``DDMx``, and ``ESx``).  Those identifiers are part of the analysis contract
and must not be renamed.  Figure and manuscript code should translate them at
the presentation boundary with the helpers in this module.
"""

from __future__ import annotations

from collections.abc import Iterable


MODEL_DISPLAY_LABELS: dict[str, str] = {
    "C": "ACC-ME",
    "E": "RF-ME",
    "ES": "ED-ME",
    "DDMx": "ACC-Coh",
    "ESx": "ED-Coh",
}

MODEL_DISPLAY_TITLES: dict[str, str] = {
    "C": "ACC-ME — Accumulation",
    "E": "RF-ME — Rapid forgetting",
    "ES": "ED-ME — Extrema detection",
    "DDMx": "ACC-Coh — Accumulation",
    "ESx": "ED-Coh — Extrema detection",
}

MODEL_ABBREVIATION_NOTE = (
    "ACC, accumulation; RF, rapid forgetting; ED, extrema detection; "
    "ME, motion energy; Coh, nominal coherence."
)


def model_display_label(model_id: str) -> str:
    """Return the compact publication label for an internal model ID."""

    return MODEL_DISPLAY_LABELS.get(model_id, model_id)


def model_display_title(model_id: str) -> str:
    """Return the publication label plus descriptive family name."""

    return MODEL_DISPLAY_TITLES.get(model_id, model_id)


def model_display_labels(model_ids: Iterable[str]) -> list[str]:
    """Translate a sequence while preserving its order."""

    return [model_display_label(model_id) for model_id in model_ids]
