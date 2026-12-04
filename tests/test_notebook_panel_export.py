from pathlib import Path

import matplotlib.pyplot as plt
from PIL import Image

from scripts.paper.notebook_panel_export import (
    allocate_revision_dir,
    copy_panel_artifacts,
    export_figure,
    export_panel,
    next_revision_stem,
)


def test_next_revision_stem_counts_multiformat_siblings_once(tmp_path: Path):
    first = next_revision_stem(tmp_path, "figure01_A")
    assert first.name == "figure01_A_v001"
    first.with_suffix(".png").touch()
    first.with_suffix(".svg").touch()
    assert next_revision_stem(tmp_path, "figure01_A").name == "figure01_A_v002"


def test_allocate_revision_dir_is_rerunnable(tmp_path: Path):
    first = allocate_revision_dir(tmp_path)
    second = allocate_revision_dir(tmp_path)
    assert first.name == "run_v001"
    assert second.name == "run_v002"
    assert first.is_dir() and second.is_dir()


def test_export_figure_writes_direct_canvas_without_crop(tmp_path: Path):
    fig, ax = plt.subplots(figsize=(3, 2))
    ax.plot([0, 1], [1, 0])
    result = export_figure(fig, tmp_path / "standalone_v001", png_dpi=600)
    plt.close(fig)
    assert result["crop"] == "none; direct figure canvas export"
    assert result["png_pixels"] == [1800, 1200]
    assert "clipPath" in result["svg"].read_text()


def test_export_panel_writes_vector_and_direct_600_dpi_raster(tmp_path: Path):
    fig, ax = plt.subplots(figsize=(4, 3))
    ax.plot([0, 1], [0, 1])
    ax.set_title("Editable panel")
    result = export_panel(
        fig,
        [0.1, 0.1, 0.8, 0.8],
        tmp_path / "panel_A_v1",
        png_dpi=600,
    )
    plt.close(fig)

    assert result["png"].exists()
    assert result["svg"].exists()
    assert result["manifest"].exists()
    assert "Editable panel" in result["svg"].read_text()
    with Image.open(result["png"]) as image:
        assert image.size == (1920, 1440)
        assert image.info["dpi"][0] > 590


def test_export_panel_refuses_implicit_overwrite(tmp_path: Path):
    fig, ax = plt.subplots()
    ax.plot([0, 1])
    stem = tmp_path / "panel_A_v1"
    export_panel(fig, [0, 0, 1, 1], stem)
    try:
        export_panel(fig, [0, 0, 1, 1], stem)
    except FileExistsError:
        pass
    else:
        raise AssertionError("implicit panel overwrite was not rejected")
    finally:
        plt.close(fig)


def test_copy_panel_artifacts_returns_destination_paths(tmp_path: Path):
    source = tmp_path / "source"
    fig, ax = plt.subplots()
    ax.plot([0, 1])
    fig.savefig(source.with_suffix(".png"), dpi=300)
    fig.savefig(source.with_suffix(".svg"))
    plt.close(fig)

    result = copy_panel_artifacts(source, tmp_path / "copied" / "panel_A_v1")
    assert result["png"].is_file()
    assert result["svg"].is_file()
    assert result["svg_quality"] == "native vector artifact"


def test_export_panel_temporarily_hides_and_restores_artists(tmp_path: Path):
    fig, axes = plt.subplots(1, 2)
    axes[0].plot([0, 1], label="kept")
    axes[1].plot([1, 0], label="hidden")
    legend = fig.legend()
    result = export_panel(
        fig,
        [0, 0, 0.5, 1],
        tmp_path / "panel_A_v1",
        hide_axes=[axes[1]],
        hide_artists=[legend],
    )
    assert axes[1].get_visible()
    assert legend.get_visible()
    assert result["hidden_axes"] == 1
    assert result["hidden_artists"] == 1
    plt.close(fig)
