from pathlib import Path

import matplotlib.pyplot as plt
from PIL import Image

from scripts.paper.notebook_panel_export import copy_panel_artifacts, export_panel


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
