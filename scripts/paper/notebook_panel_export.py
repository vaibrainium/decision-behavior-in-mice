"""Small, explicit exporters for manually revised notebook figure panels."""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path
from typing import Sequence

import matplotlib as mpl
from matplotlib.transforms import Bbox
from PIL import Image


def next_revision_stem(
    directory: str | Path,
    prefix: str,
    *,
    digits: int = 3,
) -> Path:
    """Return the next unused ``<prefix>_vNNN`` stem in ``directory``.

    Existing multi-format siblings (for example PNG, SVG and JSON) count as a
    single revision.  The exporters still perform their own collision check,
    so an unexpected concurrent write cannot overwrite an existing artifact.
    """
    if digits < 1:
        raise ValueError("digits must be positive")
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    pattern = re.compile(rf"^{re.escape(prefix)}_v(\d+)(?:\.[^.]+)?$")
    revisions = {
        int(match.group(1))
        for path in directory.iterdir()
        if (match := pattern.match(path.name)) is not None
    }
    revision = max(revisions, default=0) + 1
    return directory / f"{prefix}_v{revision:0{digits}d}"


def allocate_revision_dir(
    parent: str | Path,
    prefix: str = "run",
    *,
    digits: int = 3,
) -> Path:
    """Create and return the next unused versioned output directory."""
    if digits < 1:
        raise ValueError("digits must be positive")
    parent = Path(parent)
    parent.mkdir(parents=True, exist_ok=True)
    revision = 1
    while True:
        candidate = parent / f"{prefix}_v{revision:0{digits}d}"
        try:
            candidate.mkdir()
        except FileExistsError:
            revision += 1
        else:
            return candidate


def _available(paths: Sequence[Path], overwrite: bool) -> None:
    existing = [path for path in paths if path.exists()]
    if existing and not overwrite:
        names = ", ".join(str(path) for path in existing)
        raise FileExistsError(
            f"Panel revision already exists: {names}. Change the panel revision tag."
        )


def export_panel(
    fig,
    bounds: Sequence[float],
    stem: str | Path,
    *,
    png_dpi: int = 600,
    overwrite: bool = False,
    facecolor: str = "white",
    hide_axes: Sequence | None = None,
    hide_artists: Sequence | None = None,
) -> dict:
    """Save a normalized rectangular region of a live Matplotlib figure.

    ``bounds`` is ``(left, bottom, width, height)`` in figure coordinates.  The
    SVG preserves vector artists and editable text; the PNG is rendered directly
    at ``png_dpi`` rather than resized from another raster.
    """
    if len(bounds) != 4:
        raise ValueError("bounds must be (left, bottom, width, height)")
    left, bottom, width, height = map(float, bounds)
    if width <= 0 or height <= 0:
        raise ValueError("panel width and height must be positive")
    if png_dpi < 300:
        raise ValueError("publication panel PNGs must be rendered at >=300 dpi")

    stem = Path(stem)
    stem.parent.mkdir(parents=True, exist_ok=True)
    png = stem.with_suffix(".png")
    svg = stem.with_suffix(".svg")
    manifest = stem.with_suffix(".json")
    _available([png, svg, manifest], overwrite)

    hidden = list(hide_axes or [])
    hidden_artists = list(hide_artists or [])
    hidden_all = [*hidden, *hidden_artists]
    prior_visibility = [artist.get_visible() for artist in hidden_all]
    try:
        for artist in hidden_all:
            artist.set_visible(False)
        fig.canvas.draw()
        bbox_inches = Bbox.from_bounds(
            left * fig.get_figwidth(),
            bottom * fig.get_figheight(),
            width * fig.get_figwidth(),
            height * fig.get_figheight(),
        )
        with mpl.rc_context({"svg.fonttype": "none", "pdf.fonttype": 42}):
            fig.savefig(
                svg,
                format="svg",
                bbox_inches=bbox_inches,
                pad_inches=0,
                facecolor=facecolor,
            )
            fig.savefig(
                png,
                format="png",
                bbox_inches=bbox_inches,
                pad_inches=0,
                dpi=png_dpi,
                facecolor=facecolor,
            )
    finally:
        for artist, visible in zip(hidden_all, prior_visibility):
            artist.set_visible(visible)

    with Image.open(png) as image:
        image.verify()
    with Image.open(png) as image:
        pixel_size = list(image.size)
    record = {
        "source": "live Matplotlib figure",
        "bounds_figure_coordinates": [left, bottom, width, height],
        "figure_size_inches": list(map(float, fig.get_size_inches())),
        "panel_size_inches": [
            width * float(fig.get_figwidth()),
            height * float(fig.get_figheight()),
        ],
        "png_dpi": int(png_dpi),
        "png_pixels": pixel_size,
        "svg_text": "editable; svg.fonttype=none",
        "hidden_axes": len(hidden),
        "hidden_artists": len(hidden_artists),
    }
    manifest.write_text(json.dumps(record, indent=2) + "\n")
    return {"png": png, "svg": svg, "manifest": manifest, **record}


def export_figure(
    fig,
    stem: str | Path,
    *,
    png_dpi: int = 600,
    overwrite: bool = False,
    facecolor: str = "white",
) -> dict:
    """Save a standalone Matplotlib figure directly as SVG and PNG.

    Unlike :func:`export_panel`, this does not crop a rectangle from another
    figure.  The figure's own canvas, dimensions and layout are the exported
    subfigure.
    """
    if png_dpi < 300:
        raise ValueError("publication figure PNGs must be rendered at >=300 dpi")
    stem = Path(stem)
    stem.parent.mkdir(parents=True, exist_ok=True)
    png = stem.with_suffix(".png")
    svg = stem.with_suffix(".svg")
    manifest = stem.with_suffix(".json")
    _available([png, svg, manifest], overwrite)
    with mpl.rc_context({"svg.fonttype": "none", "pdf.fonttype": 42}):
        fig.savefig(svg, format="svg", facecolor=facecolor)
        fig.savefig(png, format="png", dpi=png_dpi, facecolor=facecolor)
    with Image.open(png) as image:
        image.verify()
    with Image.open(png) as image:
        pixel_size = list(image.size)
    record = {
        "source": "standalone Matplotlib figure",
        "figure_size_inches": list(map(float, fig.get_size_inches())),
        "png_dpi": int(png_dpi),
        "png_pixels": pixel_size,
        "svg_text": "editable; svg.fonttype=none",
        "crop": "none; direct figure canvas export",
    }
    manifest.write_text(json.dumps(record, indent=2) + "\n")
    return {"png": png, "svg": svg, "manifest": manifest, **record}


def copy_panel_artifacts(
    source_stem: str | Path,
    destination_stem: str | Path,
    *,
    overwrite: bool = False,
) -> dict:
    """Copy an existing native PNG/SVG panel pair without raster resampling."""
    source_stem = Path(source_stem)
    destination_stem = Path(destination_stem)
    sources = [source_stem.with_suffix(suffix) for suffix in (".png", ".svg")]
    if not all(path.exists() for path in sources):
        raise FileNotFoundError(f"Missing native panel pair for {source_stem}")
    destination_stem.parent.mkdir(parents=True, exist_ok=True)
    destinations = [
        destination_stem.with_suffix(".png"),
        destination_stem.with_suffix(".svg"),
    ]
    manifest = destination_stem.with_suffix(".json")
    _available([*destinations, manifest], overwrite)
    for source, destination in zip(sources, destinations):
        shutil.copy2(source, destination)

    with Image.open(destinations[0]) as image:
        image.verify()
    with Image.open(destinations[0]) as image:
        pixels = list(image.size)
        dpi = list(image.info.get("dpi", ()))
    record = {
        "source": str(source_stem),
        "method": "native artifact copy; no raster resampling",
        "png_pixels": pixels,
        "png_dpi_metadata": dpi,
        "svg_quality": "native vector artifact",
    }
    manifest.write_text(json.dumps(record, indent=2) + "\n")
    return {
        "png": destinations[0],
        "svg": destinations[1],
        "manifest": manifest,
        **record,
    }
