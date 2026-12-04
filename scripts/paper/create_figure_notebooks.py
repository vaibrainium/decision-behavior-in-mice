"""Create editable notebook mirrors of the current paper-figure scripts.

The generated notebooks intentionally contain a snapshot of each plotting script
as ordinary code cells.  This lets an author change panel positions, labels, and
styling directly in Jupyter while retaining the exact current implementation.
The generator refuses to replace an existing notebook unless ``--force`` is
given, because notebooks may contain later manual edits.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
NOTEBOOK_DIR = ROOT / "notebooks" / "paper_figures"


def markdown(source: str) -> dict:
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": source.splitlines(keepends=True),
    }


def code(source: str, *, tags: list[str] | None = None) -> dict:
    metadata = {} if tags is None else {"tags": tags}
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": metadata,
        "outputs": [],
        "source": source.splitlines(keepends=True),
    }


def notebook(cells: list[dict], sources: list[str]) -> dict:
    hashes = {
        source: hashlib.sha256((ROOT / source).read_bytes()).hexdigest()
        for source in sources
    }
    return {
        "cells": cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3 (ipykernel)",
                "language": "python",
                "name": "python3",
            },
            "language_info": {"name": "python", "version": "3.12"},
            "paper_figure_sources": hashes,
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def script_source(
    relative_path: str, replacements: dict[str, str] | None = None
) -> str:
    """Return source without its terminal command-line guard."""
    text = (ROOT / relative_path).read_text()
    lines = text.splitlines(keepends=True)
    for index, line in enumerate(lines):
        if line.startswith("if __name__"):
            lines = lines[:index]
            break
    text = "".join(lines)
    for old, new in (replacements or {}).items():
        if old not in text:
            raise ValueError(f"Notebook capture hook not found in {relative_path}: {old!r}")
        text = text.replace(old, new, 1)
    return text.rstrip() + "\n"


SETUP = """from pathlib import Path
import os
import sys
from IPython.display import Image as IPythonImage, display

try:
    _ip = get_ipython()
except NameError:
    _ip = None
if _ip is not None:
    _ip.run_line_magic('matplotlib', 'inline')
    _ip.run_line_magic('load_ext', 'autoreload')
    _ip.run_line_magic('autoreload', '2')

from config import dir_config
ROOT = Path(dir_config.project_dir).resolve()
processed_dir = Path(dir_config.data.processed)
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

BASE = ROOT / 'dissemination/paper_accumulation/draft_2026-11-15'
EXPORT_ROOT = BASE / 'notebook_exports'
EXPORT_ROOT.mkdir(parents=True, exist_ok=True)
assert processed_dir.exists(), processed_dir

from scripts.paper.notebook_panel_export import (
    allocate_revision_dir, copy_panel_artifacts, export_panel, next_revision_stem,
)
"""


def panel_export_cells(
    *,
    figure_expression: str,
    output_expression: str,
    prefix: str,
    panels: list[tuple],
) -> list[dict]:
    cells: list[dict] = []
    for panel in panels:
        label, bounds, *options = panel
        hide_axes_expression = options[0] if options else "None"
        hide_artists_expression = options[1] if len(options) > 1 else "None"
        cells.extend(
            [
                markdown(f"### Panel {label} — export PNG and SVG"),
                code(
                    f"""panel_{label.lower()}_stem = next_revision_stem(
    {output_expression} / 'panels', '{prefix}_{label}'
)
panel_{label.lower()} = export_panel(
    {figure_expression}, {bounds!r},
    panel_{label.lower()}_stem,
    png_dpi=600,
    hide_axes={hide_axes_expression},
    hide_artists={hide_artists_expression},
)
display(IPythonImage(filename=str(panel_{label.lower()}['png'])))
print(panel_{label.lower()}['svg'])
"""
                ),
            ]
        )
    return cells


def runner(
    script: str,
    arguments: str,
    image: str,
    output_expression: str,
    output_root_expression: str,
) -> str:
    return f"""# Every render gets a new run path; the plotting script creates the directory.
{output_expression} = next_revision_stem({output_root_expression}, 'run')
_script = ROOT / {script!r}
__file__ = str(_script)
_old_argv = sys.argv[:]
try:
    sys.argv = [str(_script)] + {arguments}
    main()
finally:
    sys.argv = _old_argv

_image_name = {image!r}.format(
    DISPLAY_ALTERNATIVE=globals().get('DISPLAY_ALTERNATIVE', '')
)
_image = {output_expression} / _image_name
assert _image.exists(), _image
display(IPythonImage(filename=str(_image)))
"""


def fig2() -> tuple[str, dict]:
    source = "scripts/paper/figure2_models.py"
    cells = [
        markdown("""# Figure 2 — candidate decision models

Editable reconstruction of the current conceptual model figure. The trajectories are seeded illustrations, not behavioral data or fitted predictions. Edit the source cell below to change model labels, table text, axes, or panel geometry."""),
        code(SETUP),
        markdown("""## Revision control

Exports are isolated from accepted artwork. Every render automatically creates the next `run_vNNN` directory, and every panel cell automatically creates its next revision."""),
        code("OUTPUT_ROOT = EXPORT_ROOT / 'figure02'\n"),
        markdown("""## Editable plotting source

This is a notebook snapshot of `scripts/paper/figure2_models.py`. Its generated coordinates and comparison table are provenance outputs."""),
        code(
            script_source(
                source,
                {"        plt.close(fig)\n": "        globals()['_NOTEBOOK_FIG_2'] = fig\n        plt.close(fig)\n"},
            ),
            tags=["figure-source", "editable"],
        ),
        markdown("## Render and preview"),
        code(runner(source, "['--output', str(OUTPUT)]", "figure2.png", "OUTPUT", "OUTPUT_ROOT")),
    ]
    cells.append(markdown("""## Export individual subfigures

Each cell saves one independently tagged panel as editable-text SVG and a directly rendered 600-dpi PNG. Bounds are normalized figure coordinates and can be adjusted in that panel's cell."""))
    cells.extend(
        panel_export_cells(
            figure_expression="_NOTEBOOK_FIG_2",
            output_expression="OUTPUT",
            prefix="figure02",
            panels=[("A", [0.02, 0.33, 0.97, 0.63]), ("B", [0.02, 0.0, 0.97, 0.32])],
        )
    )
    return "figure02_control_models.ipynb", notebook(cells, [source])


def fig3() -> tuple[str, dict]:
    source = "scripts/paper/assemble_figure3.py"
    cells = [
        markdown("""# Figure 3 — control-model evidence

Editable assembly of the current Figure 3 panels. This notebook preserves the accepted panel artwork and exposes the composition coordinates in the source cell. `A1` is LL+BIC and `A2` is bits/trial+BIC. The current review selection is `A2`.

This is presently an assembly notebook: component analyses remain versioned upstream artifacts. During panel review, a component can be replaced by direct plotting code without changing the other panels."""),
        code(SETUP),
        code("""OUTPUT_ROOT = EXPORT_ROOT / 'figure03'
DISPLAY_ALTERNATIVE = 'A2'  # 'A1' = LL+BIC; 'A2' = bits/trial+BIC
MODEL_FIT_STEM = BASE / 'figure3B_direct_model_points_2026-11-25_v2/figure3B_model_C'
assert MODEL_FIT_STEM.with_suffix('.png').exists()
"""),
        markdown("""## Editable composition source

Edit `positions` and the canvas dimensions in `main()` to rearrange panels. Source hashes are written to the output manifest; no panel data are recomputed by this assembly step."""),
        code(script_source(source), tags=["figure-source", "editable"]),
        markdown("## Render both metric alternatives and preview the selected one"),
        code(runner(
            source,
            "['--output', str(OUTPUT), '--behavior-first', '--panel-b', str(MODEL_FIT_STEM)]",
            "figure3_{DISPLAY_ALTERNATIVE}.png",
            "OUTPUT",
            "OUTPUT_ROOT",
        )),
    ]
    cells.append(markdown("""## Export individual subfigures

Figure 3 is currently assembled from native panel artifacts. Each cell copies the original SVG and PNG pair without raster resampling. The SVG remains the publication vector source; PNGs retain their native pixel dimensions and 240–300 dpi metadata. When a panel is rebuilt directly in this notebook, replace its copy cell with `export_panel(...)`."""))
    panel_sources = {
        "A": "DRAFT / PANELS['D']",
        "B": "DRAFT / PANELS[DISPLAY_ALTERNATIVE]",
        "C": "MODEL_FIT_STEM",
        "D": "DRAFT / PANELS['C']",
    }
    for label, source_expression in panel_sources.items():
        cells.extend(
            [
                markdown(f"### Panel {label} — export native PNG and SVG"),
                code(
                    f"""panel_{label.lower()}_stem = next_revision_stem(
    OUTPUT / 'panels', 'figure03_{label}'
)
panel_{label.lower()} = copy_panel_artifacts(
    {source_expression},
    panel_{label.lower()}_stem,
)
display(IPythonImage(filename=str(panel_{label.lower()}['png'])))
print(panel_{label.lower()}['svg'])
"""
                ),
            ]
        )
    return "figure03_control_results.ipynb", notebook(cells, [source])


def fig4() -> tuple[str, dict]:
    source = "scripts/paper/assemble_figure4_timing.py"
    cells = [
        markdown("""# Figure 4 — behavioral pulse effects

Editable reconstruction of the latest finalized Figure 4. It reuses versioned analysis outputs for the psychometric, ordinal timing, and exponential/persistence readouts; it does not refit models. Edit the source cell for layout, labels, and panel styling.

Important sampling constraint: the overall early/middle analysis has 10 mice, whereas late-pulse support has 6 mice. The notebook must retain the support labels and filtered/responded-only scope when panels are modified."""),
        code(SETUP),
        code("""OUTPUT_ROOT = EXPORT_ROOT / 'figure04'
PREVIOUS = BASE / 'figure4_revision_2026-11-18_v5'
TIMING = BASE / 'pulse_time_ordinal_2026-11-18'
INTERACTION = BASE / 'pulse_time_direction_interaction_2026-11-18'
EXPONENTIAL = BASE / 'pulse_exponential_preview_2026-11-18'
for _path in (PREVIOUS, TIMING, INTERACTION, EXPONENTIAL):
    assert _path.exists(), _path
"""),
        markdown("""## Editable plotting and assembly source

The CSVs loaded below are versioned analysis artifacts (fit estimates/bootstrap summaries), not transient display exports. Every selected source is hashed in the figure manifest."""),
        code(
            script_source(
                source,
                {"        plt.close(fig)\n": "        globals()['_NOTEBOOK_FIG_4'] = fig\n        plt.close(fig)\n"},
            ),
            tags=["figure-source", "editable"],
        ),
        markdown("## Render and preview"),
        code(runner(
            source,
            "['--previous', str(PREVIOUS), '--timing', str(TIMING), '--interaction', str(INTERACTION), '--output', str(OUTPUT), '--persistence-sequence', '--dilution-only', '--exponential-overlay', str(EXPONENTIAL), '--compact-connected']",
            "figure4.png",
            "OUTPUT",
            "OUTPUT_ROOT",
        )),
    ]
    cells.append(markdown("""## Export individual subfigures

Each panel cell saves a separately versioned SVG and 600-dpi PNG from the live Figure 4 Matplotlib object. Panel B includes both paired-parameter axes."""))
    cells.extend(
        panel_export_cells(
            figure_expression="_NOTEBOOK_FIG_4",
            output_expression="OUTPUT",
            prefix="figure04",
            panels=[
                ("A", [0.04, 0.51, 0.32, 0.43]),
                ("B", [0.35, 0.45, 0.64, 0.52], "[_ax for _ax in _NOTEBOOK_FIG_4.axes if not (_ax.get_position().y0 > .5 and _ax.get_position().x0 > .35)]", "[_NOTEBOOK_FIG_4._suptitle]"),
                ("C", [0.04, 0.07, 0.33, 0.43]),
                ("D", [0.43, 0.07, 0.41, 0.43]),
            ],
        )
    )
    return "figure04_pulse_effects.ipynb", notebook(cells, [source])


def fig5() -> tuple[str, dict]:
    pulse = "scripts/paper/figure5_pulse_only_bits.py"
    all_trials = "scripts/paper/figure5_all_trials_bits.py"
    cells = [
        markdown("""# Figure 5 — accumulation-model comparison

One notebook contains both current alternatives: **5A**, models fitted to pulse-only trials; and **5B**, models fitted to all trials. Both rank candidates by equal-mouse held-out joint bits/trial and show BIC in that same order. They are alternative figures, not simultaneous panels.

The score tables are versioned outputs of expensive cross-validation/model fits. This notebook verifies and plots them but does not rerun optimization."""),
        code(SETUP),
        code("""RUN_VARIANTS = {'5a': True, '5b': True}
OUTPUT_ROOT = EXPORT_ROOT / 'figure05'
"""),
        markdown("""## 5A — pulse-only model comparison

Edit this source cell for labels, ordering display, axes, or schematic geometry. The loader asserts 22 matched candidates, 10 mice, common test support, and the expected score/BIC winners."""),
        code(
            script_source(
                pulse,
                {"        save(fig, args.output / \"figure5_bits_ranked\")\n": "        globals()['_NOTEBOOK_FIG_5A'] = fig\n        save(fig, args.output / \"figure5_bits_ranked\")\n"},
            ),
            tags=["figure-source", "editable", "variant-5a"],
        ),
        code("""if RUN_VARIANTS['5a']:
    OUTPUT_5A = next_revision_stem(OUTPUT_ROOT / '5a_pulse_only', 'run')
    _script = ROOT / 'scripts/paper/figure5_pulse_only_bits.py'
    __file__ = str(_script)
    _old_argv = sys.argv[:]
    try:
        sys.argv = [str(_script), '--output', str(OUTPUT_5A)]
        main()
    finally:
        sys.argv = _old_argv
    display(IPythonImage(filename=str(OUTPUT_5A / 'figure5_bits_ranked.png')))
"""),
        markdown("""## 5B — all-trial model comparison

This source cell is intentionally separate so running it redefines its own constants and functions before rendering 5B."""),
        code(
            script_source(
                all_trials,
                {"        save(fig, args.output / \"figure5_all_trials_bits\")\n": "        globals()['_NOTEBOOK_FIG_5B'] = fig\n        save(fig, args.output / \"figure5_all_trials_bits\")\n"},
            ),
            tags=["figure-source", "editable", "variant-5b"],
        ),
        code("""if RUN_VARIANTS['5b']:
    OUTPUT_5B = next_revision_stem(OUTPUT_ROOT / '5b_all_trials', 'run')
    _script = ROOT / 'scripts/paper/figure5_all_trials_bits.py'
    __file__ = str(_script)
    _old_argv = sys.argv[:]
    try:
        sys.argv = [str(_script), '--output', str(OUTPUT_5B)]
        main()
    finally:
        sys.argv = _old_argv
    display(IPythonImage(filename=str(OUTPUT_5B / 'figure5_all_trials_bits.png')))
"""),
    ]
    cells.append(markdown("""## Export individual subfigures

Each alternative has independent cells for its conceptual panel A and comparison panel B. SVG text remains editable and each PNG is rendered directly at 600 dpi."""))
    cells.extend(
        panel_export_cells(
            figure_expression="_NOTEBOOK_FIG_5A",
            output_expression="OUTPUT_5A",
            prefix="figure05a",
            panels=[("A", [0.02, 0.69, 0.96, 0.28]), ("B", [0.02, 0.04, 0.96, 0.68])],
        )
    )
    cells.extend(
        panel_export_cells(
            figure_expression="_NOTEBOOK_FIG_5B",
            output_expression="OUTPUT_5B",
            prefix="figure05b",
            panels=[("A", [0.02, 0.77, 0.96, 0.21]), ("B", [0.02, 0.03, 0.96, 0.70])],
        )
    )
    return "figure05_model_comparison.ipynb", notebook(cells, [pulse, all_trials])


def fig6() -> tuple[str, dict]:
    all_trials = "scripts/paper/figure6_best_all_trial_fit.py"
    pulse = "scripts/paper/figure6_best_pulse_only_fit.py"
    cells = [
        markdown("""# Figure 6 — selected models against behavior

One notebook contains both alternatives: **6A**, the best all-trial model; and **6B**, the best pulse-only model. Observations are points with between-mouse SEM. Model probabilities are direct saved model points connected only across tested coherences—no descriptive logistic curve is fit to model output.

The saved full-fit simulations are versioned fit products. These panels are goodness-of-fit displays, not held-out validation; controls in 6B are predictions rather than fitted trials."""),
        code(SETUP),
        code("""RUN_VARIANTS = {'6a': True, '6b': True}
OUTPUT_ROOT = EXPORT_ROOT / 'figure06'
"""),
        markdown("## 6A — all-trial winner (editable source)"),
        code(
            script_source(
                all_trials,
                {"        plt.close(fig)\n": "        globals()['_NOTEBOOK_FIG_6A'] = fig\n        plt.close(fig)\n"},
            ),
            tags=["figure-source", "editable", "variant-6a"],
        ),
        code("""if RUN_VARIANTS['6a']:
    OUTPUT_6A = next_revision_stem(OUTPUT_ROOT / '6a_all_trials', 'run')
    _script = ROOT / 'scripts/paper/figure6_best_all_trial_fit.py'
    __file__ = str(_script)
    _old_argv = sys.argv[:]
    try:
        sys.argv = [str(_script), '--output', str(OUTPUT_6A)]
        main()
    finally:
        sys.argv = _old_argv
    display(IPythonImage(filename=str(OUTPUT_6A / 'figure6a_all_trial_model_fit.png')))
"""),
        markdown("## 6B — pulse-only winner (editable source)"),
        code(
            script_source(
                pulse,
                {"        plt.close(fig)\n": "        globals()['_NOTEBOOK_FIG_6B'] = fig\n        plt.close(fig)\n"},
            ),
            tags=["figure-source", "editable", "variant-6b"],
        ),
        code("""if RUN_VARIANTS['6b']:
    OUTPUT_6B = next_revision_stem(OUTPUT_ROOT / '6b_pulse_only', 'run')
    _script = ROOT / 'scripts/paper/figure6_best_pulse_only_fit.py'
    __file__ = str(_script)
    _old_argv = sys.argv[:]
    try:
        sys.argv = [str(_script), '--output', str(OUTPUT_6B)]
        main()
    finally:
        sys.argv = _old_argv
    display(IPythonImage(filename=str(OUTPUT_6B / 'figure6b_pulse_only_model_fit.png')))
"""),
    ]
    cells.append(markdown("""## Export individual subfigures

For each model-fit alternative, panel A is the four-condition psychometric row and panel B is the corresponding RT row. Each cell writes its own SVG and 600-dpi PNG revision."""))
    for variation, figure_expression, output_expression in [
        ("figure06a", "_NOTEBOOK_FIG_6A", "OUTPUT_6A"),
        ("figure06b", "_NOTEBOOK_FIG_6B", "OUTPUT_6B"),
    ]:
        cells.extend(
            panel_export_cells(
                figure_expression=figure_expression,
                output_expression=output_expression,
                prefix=variation,
                panels=[
                    ("A", [0.00, 0.43, 0.99, 0.46], f"{figure_expression}.axes[4:]"),
                    ("B", [0.00, 0.12, 0.99, 0.44], f"{figure_expression}.axes[:4]"),
                ],
            )
        )
    return "figure06_model_fits.ipynb", notebook(cells, [all_trials, pulse])


def fig7() -> tuple[str, dict]:
    source = "scripts/paper/figure7_simulated_pulse_checks.py"
    cells = [
        markdown("""# Figure 7 — fixed-parameter predictive checks

This notebook renders **7A** for the Figure 6A all-trial winner and **7B** for the Figure 6B pulse-only winner. It compares observed pulse-choice shifts, onset-stage influence, and dilution-adjusted persistence with fixed-parameter simulations. No decision-model parameters are fit here.

The model lines are predictive checks, not proof that temporal attenuation uniquely identifies leak. The remaining early-pulse/timing mismatch is part of the result."""),
        code(SETUP),
        code("""RUN_VARIANTS = {'7a': True, '7b': True}
OUTPUT_ROOT = EXPORT_ROOT / 'figure07'
"""),
        markdown("""## Editable plotting source

The source cell recomputes displayed summaries from the versioned fit browser and fixed-seed readout tables; its CSV exports are notebook outputs for provenance."""),
        code(
            script_source(
                source,
                {"        plt.close(fig)\n": "        globals()[f'_NOTEBOOK_FIG_{variation.upper()}'] = fig\n        plt.close(fig)\n"},
            ),
            tags=["figure-source", "editable"],
        ),
        markdown("## Render and preview both alternatives"),
        code("""RUN_DIR = allocate_revision_dir(OUTPUT_ROOT)
OUTPUTS = {key: RUN_DIR / key for key in RUN_VARIANTS}
for _variation, _run in RUN_VARIANTS.items():
    if not _run:
        continue
    __file__ = str(ROOT / 'scripts/paper/figure7_simulated_pulse_checks.py')
    render(_variation, OUTPUTS[_variation])
    display(IPythonImage(filename=str(OUTPUTS[_variation] / f'figure_{_variation}.png')))
"""),
    ]
    cells.append(markdown("""## Export individual subfigures

Panels A–C can be saved independently for both 7A and 7B. Each cell produces editable-text SVG and a directly rendered 600-dpi PNG."""))
    for variation in ("7A", "7B"):
        figure_expression = f"_NOTEBOOK_FIG_{variation}"
        panel_bounds = [
            ("A", [0.00, 0.12, 0.35, 0.70], f"{figure_expression}.axes[1:]", f"{figure_expression}.legends"),
            ("B", [0.30, 0.12, 0.38, 0.70], f"[{figure_expression}.axes[0], {figure_expression}.axes[2]]", f"{figure_expression}.legends"),
            ("C", [0.63, 0.12, 0.37, 0.70], f"{figure_expression}.axes[:2]", f"{figure_expression}.legends"),
        ]
        cells.extend(
            panel_export_cells(
                figure_expression=figure_expression,
                output_expression=f"OUTPUTS['{variation.lower()}']",
                prefix=f"figure{variation.lower()}",
                panels=panel_bounds,
            )
        )
    return "figure07_predictive_checks.ipynb", notebook(cells, [source])


def main() -> None:
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    NOTEBOOK_DIR.mkdir(parents=True, exist_ok=True)
    for filename, payload in [fig2(), fig3(), fig4(), fig5(), fig6(), fig7()]:
        destination = NOTEBOOK_DIR / filename
        if destination.exists() and not args.force:
            raise FileExistsError(
                f"Refusing to replace manually editable notebook: {destination}"
            )
        destination.write_text(json.dumps(payload, indent=1, ensure_ascii=False) + "\n")
        print(destination.relative_to(ROOT))


if __name__ == "__main__":
    main()
