import json
from pathlib import Path

import numpy as np

import scripts.ddm.figure5_model_recovery as recovery


def tiny_inputs():
    mice = np.array(["A", "A", "B", "B"])
    return {"subject_id": mice}


def test_registered_grid_sizes_and_order(monkeypatch):
    monkeypatch.setattr(recovery, "EXPECTED_MICE", 2)
    pairs = recovery.dataset_grid(tiny_inputs())
    fits = recovery.fit_grid(tiny_inputs())
    assert len(pairs) == 2 * 6 * 2
    assert len(fits) == 2 * 6 * 2 * 6
    assert fits[0] == {
        "mouse": "A", "generator": "power_leak_urgency", "replicate": 0,
        "candidate": "power_leak_urgency",
    }
    assert fits[5]["candidate"] == "norm_leak"


def test_train_and_test_seeds_are_stable_and_independent():
    base = recovery.stable_seed("figure5-six-recovery", "DBM12", "power_leak_urgency", 0)
    assert base == 530788189
    assert base != ((base + 1) & 0xFFFFFFFF)


def test_eligibility_is_applied_once_and_keeps_source_rows():
    payload, excluded = recovery.eligible_payload(
        rt=np.array([0.3, np.inf, 1.2]),
        choice=np.array([1, -1, 0]),
        condition=np.array([7, 8, 9]),
        rows=np.array([11, 12, 13]),
        trial_ids=np.array(["x", "y", "z"]),
    )
    assert excluded == 1
    assert payload["choice"].tolist() == [1, 0]
    assert payload["input_row"].tolist() == [11, 13]
    assert payload["trial_id"].tolist() == ["x", "z"]


def test_content_digest_ignores_mapping_order_but_not_values():
    a = np.array([1, 2, 3], dtype=np.int16)
    b = np.array([0.1, 0.2], dtype=np.float64)
    assert recovery.array_digest(a=a, b=b) == recovery.array_digest(b=b, a=a)
    assert recovery.array_digest(a=a, b=b) != recovery.array_digest(a=a + 1, b=b)


def test_every_family_has_an_explicit_figure5_specification():
    assert tuple(recovery.FAMILIES) == recovery.FAMILY_ORDER
    assert recovery.FAMILIES["power_ugm"]["ugm"] is True
    assert recovery.FAMILIES["power_ugm"]["front_end"] == "power"
    assert recovery.FAMILIES["norm_leak"]["front_end"] == "norm"
    assert recovery.FAMILIES["leak_urgency"]["front_end"] is None
