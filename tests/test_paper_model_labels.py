from scripts.paper.model_labels import (
    MODEL_ABBREVIATION_NOTE,
    model_display_label,
    model_display_labels,
    model_display_title,
)

from pathlib import Path


def test_control_model_display_labels_are_canonical():
    assert model_display_labels(["C", "E", "ES", "DDMx", "ESx"]) == [
        "ACC-ME",
        "RF-ME",
        "ED-ME",
        "ACC-Coh",
        "ED-Coh",
    ]


def test_model_titles_and_unknown_ids():
    assert model_display_title("E") == "RF-ME — Rapid forgetting"
    assert model_display_title("ESx") == "ED-Coh — Extrema detection"
    assert model_display_label("pulse_norm_ugm_no_sv") == "pulse_norm_ugm_no_sv"


def test_abbreviation_note_defines_all_tokens():
    for token in ("ACC", "RF", "ED", "ME", "Coh"):
        assert f"{token}," in MODEL_ABBREVIATION_NOTE


def test_active_manuscript_sources_do_not_expose_legacy_labels():
    root = Path(__file__).resolve().parents[1]
    draft = root / "dissemination/paper_accumulation/draft_2026-11-15"
    active = [draft / name for name in ("methods.md", "results.md", "working_draft_v3.md")]
    banned = ("DDMx", "ESx", "model C", "Model C", "alternative-minus-C")
    for path in active:
        text = path.read_text()
        for token in banned:
            assert token not in text, f"{path}: legacy presentation label {token!r}"
