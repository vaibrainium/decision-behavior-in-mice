#!/usr/bin/env python3
"""Create a PDF-layout notebook from standalone panel source cells.

The supplied PDF is a layout specification only. The generated notebook copies
setup/data and individual panel-drawing code from the existing figure notebooks.
It never calls their composite functions or imports rendered complete figures.
"""

from __future__ import annotations

import argparse
import json
import uuid
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
NOTEBOOK_ROOT = ROOT / "notebooks" / "paper_figures"
OUTPUT = NOTEBOOK_ROOT / "selected_figures_pdf_layout.ipynb"


def source_cell(notebook: str, index: int) -> str:
    payload = json.loads((NOTEBOOK_ROOT / notebook).read_text())
    return "".join(payload["cells"][index].get("source", []))


def definitions_only(notebook: str, index: int, marker: str) -> str:
    text = source_cell(notebook, index)
    if marker not in text:
        raise RuntimeError(f"marker {marker!r} absent from {notebook} cell {index}")
    return text.split(marker, 1)[0].rstrip() + "\n"


def figure06_individual_code() -> str:
    """Keep individual plot functions; omit the source composite function."""
    text = source_cell("figure06_two_column_playground.ipynb", 3)
    start, resume = "def draw_composite", "def save_figure"
    if start not in text or resume not in text:
        raise RuntimeError("Figure 6 individual/composite boundaries changed")
    return text.split(start, 1)[0].rstrip() + "\n\n" + resume + text.split(resume, 1)[1]


def figure05_lineage_draw_code() -> str:
    """Adapt the standalone lineage panel to a supplied page rectangle."""
    text = definitions_only(
        "figure05_model_comparison_alternatives.ipynb", 27, "model_lineage_fig"
    )
    replacements = {
        "def make_all_trial_model_lineage(frame,special):":
            "def draw_all_trial_model_lineage(fig,rect,frame,special):\n"
            "    x0,y0,width,height=rect\n"
            "    def mapped(local):\n"
            "        x,y,w,h=local\n"
            "        return [x0+x*width,y0+y*height,w*width,h*height]",
        "    fig=plt.figure(figsize=(180*MM,178*MM))\n": "",
        "fig.add_axes([.025,.075,.46,.84])": "fig.add_axes(mapped([.025,.075,.46,.84]))",
        "fig.add_axes([.57,.075,.17,.84],sharey=ax_tree)": "fig.add_axes(mapped([.57,.075,.17,.84]),sharey=ax_tree)",
        "fig.add_axes([.82,.075,.16,.84],sharey=ax_tree)": "fig.add_axes(mapped([.82,.075,.16,.84]),sharey=ax_tree)",
        "    fig.suptitle('All-trial model lineage and scores',x=.025,y=.97,ha='left',fontsize=10)":
            "    fig.text(x0+.025*width,y0+.97*height,'All-trial model lineage and scores',ha='left',va='top',fontsize=10)",
        "    fig.text(.025,.022,'All 42 leaves are strictly sorted by held-out bits/trial (rank 1 at top); BIC retains the same row order. Black path and diamonds identify the winner.',fontsize=5.8,color='.3')":
            "    fig.text(x0+.025*width,y0+.022*height,'All 42 leaves are strictly sorted by held-out bits/trial (rank 1 at top); BIC retains the same row order. Black path and diamonds identify the winner.',fontsize=5.8,color='.3')",
        "    return fig,(ax_tree,ax_bits,ax_bic),factors":
            "    return (ax_tree,ax_bits,ax_bic),factors",
    }
    for old, new in replacements.items():
        if old not in text:
            raise RuntimeError(f"Figure 5 lineage source changed; missing {old!r}")
        text = text.replace(old, new, 1)
    return text


FIGURE05_SCORE_DRAW = r'''def draw_all_trial_model_score(fig,rect,frame,special):
    """Compact 42-model lineage with aligned held-out and BIC score columns."""
    x0,y0,width,height=rect
    def mapped(local):
        x,y,w,h=local
        return [x0+x*width,y0+y*height,w*width,h*height]

    factors=frame.copy()
    pieces=factors['display_label'].str.split(' · ',expand=True)
    factors['input_mapping']=pieces[0]
    factors['dynamics']=pieces[1]
    factors['sv_state']=pieces[2]
    factors['model_family']=factors['group'].str.removeprefix('All trials, ')
    family_order=['linear motion energy','normalization','power law','coherence sequence','urgency-gating region','free pulse weight']
    family_display={
        'linear motion energy':'Linear motion energy',
        'normalization':'Normalized motion energy',
        'power law':'Power-law motion energy',
        'coherence sequence':'Coherence sequence',
        'urgency-gating region':'Urgency-gating input',
        'free pulse weight':'Free pulse weights',
    }
    colors=dict(zip(family_order,mpl.colormaps['tab10'].colors[:len(family_order)]))

    def subfamily(row):
        if row.model_family=='urgency-gating region':
            return row.input_mapping
        if row.model_family=='free pulse weight':
            return 'Time-specific weight' if 'by time' in row.display_label else 'Shared weight'
        return row.dynamics

    factors['subfamily']=factors.apply(subfamily,axis=1)
    factors=factors.sort_values('mean_joint_test_bits_per_trial',ascending=False).reset_index(drop=True)
    factors['heldout_rank']=np.arange(1,len(factors)+1)
    factors['y']=np.arange(len(factors),dtype=float)
    assert len(factors)==42,len(factors)

    best=factors.iloc[0]
    assert best.family=='power_leak_urgency',best.family
    assert factors.loc[factors.bic.idxmin(),'family']==best.family
    winner_y=float(best.y)
    family_y=factors.groupby('model_family',sort=False).y.mean().to_dict()
    subfamily_y=factors.groupby(['model_family','subfamily'],sort=False).y.mean().to_dict()

    packed=[]
    for family,desired in sorted(family_y.items(),key=lambda item:item[1]):
        packed.append([family,max(desired,packed[-1][1]+3.0) if packed else desired])
    overflow=packed[-1][1]-factors.y.max()
    if overflow>0:
        for item in packed:
            item[1]-=overflow
    for idx in range(len(packed)-2,-1,-1):
        packed[idx][1]=min(packed[idx][1],packed[idx+1][1]-3.0)
    family_label_y=dict(packed)

    ax_tree=fig.add_axes(mapped([.025,.09,.49,.82]))
    ax_bits=fig.add_axes(mapped([.60,.09,.16,.82]),sharey=ax_tree)
    ax_bic=fig.add_axes(mapped([.82,.09,.16,.82]),sharey=ax_tree)

    def elbow(ax,x_start,y_start,x_end,y_end,**kwargs):
        x_mid=(x_start+x_end)/2
        ax.plot([x_start,x_mid,x_mid,x_end],[y_start,y_start,y_end,y_end],solid_capstyle='round',**kwargs)

    family_x,trunk_x,subfamily_x,leaf_x=.18,.55,1.02,1.48
    for family in family_order:
        color=colors[family]
        rows=factors.model_family.eq(family)
        label_y=family_label_y[family]
        fy=family_y[family]
        # Keep the label-to-line leader horizontal, as in a conventional
        # lineage key.  Any vertical routing begins only after that leader.
        ax_tree.plot([family_x,trunk_x],[label_y,label_y],color=color,lw=.75,
                     alpha=.72,solid_capstyle='round',zorder=1)
        ax_tree.plot([trunk_x,trunk_x],[label_y,fy],color=color,lw=.75,
                     alpha=.72,solid_capstyle='round',zorder=1)
        ax_tree.scatter(family_x,label_y,s=11,color=color,edgecolor='white',linewidth=.3,zorder=3)
        ax_tree.text(family_x-.035,label_y,f"{family_display[family]} ({rows.sum()})",
                     ha='right',va='center',fontsize=9,fontweight='bold',color=color,zorder=4)
        for sub in factors.loc[rows,'subfamily'].drop_duplicates():
            sy=subfamily_y[(family,sub)]
            elbow(ax_tree,trunk_x,fy,subfamily_x,sy,color=color,lw=.6,alpha=.55,zorder=1)
            leaf_rows=factors.index[rows & factors.subfamily.eq(sub)]
            for idx in leaf_rows:
                ly=factors.at[idx,'y']
                elbow(ax_tree,subfamily_x,sy,leaf_x,ly,color=color,lw=.45,alpha=.42,zorder=1)
                ax_tree.scatter(leaf_x,ly,s=6,color=color,edgecolor='none',zorder=2)

    winner_family=best.model_family
    winner_sub=best.subfamily
    winner_label_y=family_label_y[winner_family]
    ax_tree.plot([family_x,trunk_x],[winner_label_y,winner_label_y],color='black',lw=1.7,
                 solid_capstyle='round',zorder=5)
    ax_tree.plot([trunk_x,trunk_x],[winner_label_y,family_y[winner_family]],color='black',lw=1.7,
                 solid_capstyle='round',zorder=5)
    elbow(ax_tree,trunk_x,family_y[winner_family],subfamily_x,subfamily_y[(winner_family,winner_sub)],color='black',lw=1.7,zorder=5)
    elbow(ax_tree,subfamily_x,subfamily_y[(winner_family,winner_sub)],leaf_x,winner_y,color='black',lw=1.7,zorder=5)
    ax_tree.scatter(leaf_x,winner_y,marker='D',s=32,color='black',zorder=7)
    ax_tree.text(leaf_x-.07,winner_y,winner_sub,ha='right',va='center',fontsize=9,
                 fontweight='bold',color='black',bbox=dict(facecolor='white',edgecolor='none',pad=.2),zorder=7)
    ax_tree.set_xlim(-2.10,1.62)
    ax_tree.set_title('Model lineage',fontsize=10,pad=7)
    ax_tree.set_axis_off()

    specs=[
        (ax_bits,'mean_joint_test_bits_per_trial','Held-out prediction','bits/trial  → better'),
        (ax_bic,'bic','Complexity-penalized\nfit','BIC  better ←'),
    ]
    for ax,metric,title,xlabel in specs:
        for family in family_order:
            rows=factors.model_family.eq(family)
            ax.scatter(factors.loc[rows,metric],factors.loc[rows,'y'],s=12,
                       color=colors[family],edgecolor='black',linewidth=.25,alpha=.85,zorder=2)
        ax.axvline(best[metric],color='black',lw=1.5,zorder=1)
        ax.scatter(best[metric],winner_y,marker='D',s=34,color='black',zorder=5)
        ax.set_title(title,fontsize=9 if ax is ax_bic else 10,pad=7)
        ax.set_xlabel(xlabel,fontsize=10)
        ax.tick_params(axis='x',labelsize=9)
        rank_rows=factors.heldout_rank.isin([1,5,10,20,30,40])
        ax.set_yticks(factors.loc[rank_rows,'y'])
        if ax is ax_bits:
            ax.set_yticklabels(factors.loc[rank_rows,'heldout_rank'].map(lambda value:f'#{value}'),fontsize=9,color='.4')
            ax.tick_params(axis='y',left=False,labelleft=True,pad=3)
        else:
            ax.tick_params(axis='y',left=False,labelleft=False)
            ax.xaxis.set_major_formatter(mpl.ticker.FuncFormatter(lambda value,_:f'{value/1000:.0f}K'))
        ax.spines[['top','right','left']].set_visible(False)

    ymax=factors.y.max()+.6
    for ax in (ax_tree,ax_bits,ax_bic):
        ax.set_ylim(ymax,-.8)
    fig.text(x0+.025*width,y0+.975*height,'B. Model score',ha='left',va='top',fontsize=10)
    return (ax_tree,ax_bits,ax_bic),factors
'''


def markdown(text: str) -> dict:
    return {
        "cell_type": "markdown", "id": uuid.uuid4().hex[:8], "metadata": {},
        "source": text.splitlines(keepends=True),
    }


def code(text: str) -> dict:
    compile(text, "<generated-notebook-cell>", "exec")
    return {
        "cell_type": "code", "execution_count": None,
        "id": uuid.uuid4().hex[:8], "metadata": {}, "outputs": [],
        "source": text.splitlines(keepends=True),
    }


COMMON = r'''from pathlib import Path
import hashlib
import json
import os
import shutil
import sys

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd
from IPython.display import display

try:
    _ip = get_ipython()
except NameError:
    _ip = None
if _ip is not None:
    _ip.run_line_magic('matplotlib', 'inline')

from config import dir_config
ROOT = Path(dir_config.project_dir).resolve()
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

from scripts.paper.notebook_panel_export import next_revision_stem

MM = 1 / 25.4
PAGE_SIZE = (180 * MM, 101.25 * MM)  # 16:9, matching the supplied PDF
PDF_LAYOUT_OUTPUT = ROOT / 'dissemination/paper_accumulation/draft_2026-11-15/notebook_exports/selected_figures_pdf_layout'
PDF_LAYOUT_OUTPUT.mkdir(parents=True, exist_ok=True)
INDIVIDUAL_PANEL_OUTPUT = PDF_LAYOUT_OUTPUT / 'individual_panel_exports'
INDIVIDUAL_PANEL_OUTPUT.mkdir(parents=True, exist_ok=True)
PUBLICATION_TICK_SIZE = 9
PUBLICATION_AXIS_LABEL_SIZE = 10
PUBLICATION_NOTE_SIZE = 9
TASK_ILLUSTRATION = ROOT / 'notebooks/paper_figures/assets/figure01_task_illustration_from_figures1_pdf.png'
SOURCE_PDF = ROOT / 'Figures (1).pdf'
assert TASK_ILLUSTRATION.exists(), TASK_ILLUSTRATION
assert SOURCE_PDF.exists(), SOURCE_PDF
SOURCE_PDF_SHA256 = hashlib.sha256(SOURCE_PDF.read_bytes()).hexdigest()

def pdf_rect(x, y, width, height):
    return [x / 960, y / 540, width / 960, height / 540]

def mapped_rect(outer, inner):
    ox, oy, ow, oh = outer
    ix, iy, iw, ih = inner
    return [ox + ix * ow, oy + iy * oh, iw * ow, ih * oh]

def mapped_point(outer, x, y):
    ox, oy, ow, oh = outer
    return ox + x * ow, oy + y * oh

def artist_snapshot(fig):
    return set(fig.findobj())

def scale_new_artists(fig, before, factor):
    """Scale a newly drawn standalone panel as PDF placement scales artwork."""
    for artist in set(fig.findobj()) - before:
        if isinstance(artist, mpl.text.Text):
            artist.set_fontsize(artist.get_fontsize() * factor)
        elif isinstance(artist, mpl.lines.Line2D):
            artist.set_linewidth(artist.get_linewidth() * factor)
            artist.set_markersize(artist.get_markersize() * factor)
            artist.set_markeredgewidth(artist.get_markeredgewidth() * factor)
        elif isinstance(artist, mpl.patches.Patch):
            artist.set_linewidth(artist.get_linewidth() * factor)
        elif isinstance(artist, mpl.collections.Collection):
            linewidths = artist.get_linewidths()
            if len(linewidths):
                artist.set_linewidths(np.asarray(linewidths) * factor)
            if hasattr(artist, 'get_sizes'):
                sizes = artist.get_sizes()
                if len(sizes):
                    artist.set_sizes(np.asarray(sizes) * factor**2)

def apply_publication_typography(fig):
    """Enforce the author's final-size typography on every plotted panel."""
    for ax in fig.axes:
        if not ax.axison:
            continue
        ax.tick_params(axis='both', which='both', labelsize=PUBLICATION_TICK_SIZE)
        ax.xaxis.label.set_fontsize(PUBLICATION_AXIS_LABEL_SIZE)
        ax.yaxis.label.set_fontsize(PUBLICATION_AXIS_LABEL_SIZE)
        if hasattr(ax, 'zaxis'):
            ax.zaxis.label.set_fontsize(PUBLICATION_AXIS_LABEL_SIZE)
        for note in ax.texts:
            text = note.get_text().strip()
            if text and not (len(text) == 1 and text in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'):
                if note.get_fontsize() < PUBLICATION_NOTE_SIZE:
                    note.set_fontsize(PUBLICATION_NOTE_SIZE)
    return fig

def save_pdf_layout(fig, stem):
    target = next_revision_stem(PDF_LAYOUT_OUTPUT / stem, stem)
    target.parent.mkdir(parents=True, exist_ok=True)
    paths = {'svg': target.with_suffix('.svg'), 'png': target.with_suffix('.png')}
    with mpl.rc_context({'svg.fonttype': 'none', 'pdf.fonttype': 42,
                         'ps.fonttype': 42, 'savefig.bbox': None}):
        fig.savefig(paths['svg'], facecolor='white')
        fig.savefig(paths['png'], dpi=600, facecolor='white')
    return paths

def save_editable_panel(fig, figure_group, stem):
    apply_publication_typography(fig)
    target_dir = INDIVIDUAL_PANEL_OUTPUT / figure_group
    target_dir.mkdir(parents=True, exist_ok=True)
    target = next_revision_stem(target_dir, stem)
    paths = {'svg': target.with_suffix('.svg'), 'png': target.with_suffix('.png')}
    with mpl.rc_context({'svg.fonttype': 'none', 'pdf.fonttype': 42,
                         'ps.fonttype': 42, 'savefig.bbox': None}):
        fig.savefig(paths['svg'], facecolor='white')
        fig.savefig(paths['png'], dpi=600, facecolor='white')
    return paths

print('Output:', PDF_LAYOUT_OUTPUT)
print('Source PDF SHA256:', SOURCE_PDF_SHA256)
'''


FIGURE1_PANELS = r'''figure01_panel_files = {}
with plt.rc_context(STYLE):
    panel01_A_fig, panel01_A_ax = plt.subplots(figsize=PANEL_SIZE['A'], layout='constrained')
    draw_A(panel01_A_ax)
    panel01_B_fig, panel01_B_ax = plt.subplots(figsize=PANEL_SIZE['B'], layout='constrained')
    draw_B(panel01_B_ax)
    for note in panel01_B_ax.texts:
        if note.get_text().strip() == 'responses allowed':
            note.set_visible(False)
    panel01_C_fig, panel01_C_ax = plt.subplots(figsize=PANEL_SIZE['C'], layout='constrained')
    draw_C(panel01_C_ax)
    panel01_D_fig, panel01_D_ax = plt.subplots(figsize=PANEL_SIZE['D'], layout='constrained')
    draw_D(panel01_D_ax)
for letter, fig in {'A': panel01_A_fig, 'B': panel01_B_fig,
                    'C': panel01_C_fig, 'D': panel01_D_fig}.items():
    figure01_panel_files[letter] = save_editable_panel(fig, 'figure01', f'figure01_{letter}')
    plt.close(fig)
print('Figure 1 individual panels:', figure01_panel_files)
'''


FIGURE2_PANELS = r'''figure02_panel_files = {}
with plt.rc_context(STYLE):
    panel02_A_fig = plt.figure(figsize=PANEL_SIZE['A'])
    panel02_A_fig.suptitle('Candidate decision rules', x=.06, ha='left', fontsize=10)
    draw_A(panel02_A_fig, left=.15, right=.985, bottom=.22, top=.78, description_y=.09)
    panel02_A_fig.text(.15, .02, MODEL_ABBREVIATION_NOTE +
                       ' Illustrative trajectories; scales normalized separately.',
                       fontsize=6.2, color='.35')
    panel02_B_fig = plt.figure(figsize=PANEL_SIZE['B'])
    panel02_B_fig.suptitle('Tested model implementations', x=.06, ha='left', fontsize=10)
    draw_B(panel02_B_fig, table_rect=[.06, .16, .92, .64])
    panel02_B_fig.text(.06, .05, MODEL_ABBREVIATION_NOTE, fontsize=6.2, color='.35')
for letter, fig in {'A': panel02_A_fig, 'B': panel02_B_fig}.items():
    figure02_panel_files[letter] = save_editable_panel(fig, 'figure02', f'figure02_{letter}')
    plt.close(fig)
print('Figure 2 individual panels:', figure02_panel_files)
'''


FIGURE3_PANELS = r'''figure03_panel_files = {}
with plt.rc_context(STYLE):
    panel03_A_fig, panel03_A_ax = plt.subplots(figsize=(112*MM, 86*MM), layout='constrained')
    draw_panel_A(panel03_A_ax)
    panel03_B_fig, panel03_B_ax = plt.subplots(figsize=(112*MM, 86*MM), layout='constrained')
    draw_panel_B_dual(panel03_B_ax, metric='bits')
    panel03_C_fig, panel03_C_axes = plt.subplots(1, 2, figsize=(180*MM, 86*MM), layout='constrained')
    draw_panel_C(*panel03_C_axes)
    panel03_D_fig, panel03_D_ax = plt.subplots(figsize=(95*MM, 90*MM), layout='constrained')
    draw_panel_D(panel03_D_ax, fig=panel03_D_fig)
for letter, fig in {'A': panel03_A_fig, 'B': panel03_B_fig,
                    'C': panel03_C_fig, 'D': panel03_D_fig}.items():
    figure03_panel_files[letter] = save_editable_panel(fig, 'figure03', f'figure03_{letter}')
    plt.close(fig)
print('Figure 3 individual panels:', figure03_panel_files)
'''


FIGURE4_PANELS = r'''figure04_panel_files = {}
with plt.rc_context(STYLE):
    panel04_A_fig, panel04_A_ax = plt.subplots(figsize=(85*MM, 82*MM), layout='constrained')
    draw_A(panel04_A_ax)
    panel04_B_fig, panel04_B_axes = plt.subplots(1, 2, figsize=(150*MM, 82*MM), layout='constrained')
    draw_B(panel04_B_axes)
    panel04_B_fig.suptitle('Paired pulse psychometric parameters', fontsize=8.5,
                           x=.08, y=.99, ha='left')
    panel04_C_fig, panel04_C_ax = plt.subplots(figsize=(105*MM, 82*MM), layout='constrained')
    draw_C(panel04_C_ax)
    panel04_D_fig, panel04_D_ax = plt.subplots(figsize=(120*MM, 82*MM), layout='constrained')
    draw_D(panel04_D_ax)
for letter, fig in {'A': panel04_A_fig, 'B': panel04_B_fig,
                    'C': panel04_C_fig, 'D': panel04_D_fig}.items():
    figure04_panel_files[letter] = save_editable_panel(fig, 'figure04', f'figure04_{letter}')
    plt.close(fig)
print('Figure 4 individual panels:', figure04_panel_files)
'''


FIGURE5_PANELS = r'''figure05_panel_files = {}
with plt.rc_context(STYLE):
    panel05_A_fig, panel05_A_ax = plt.subplots(figsize=(82*MM, 120*MM), layout='constrained')
    draw_all_trial_schematic(panel05_A_ax, letter='A')
    panel05_B_fig = plt.figure(figsize=(180*MM, 170*MM))
    panel05_B_axes, panel05_B_table = draw_all_trial_model_score(
        panel05_B_fig, [0, 0, 1, 1], all_scores, None)
for letter, fig in {'A': panel05_A_fig, 'B': panel05_B_fig}.items():
    figure05_panel_files[letter] = save_editable_panel(fig, 'figure05', f'figure05_{letter}')
    plt.close(fig)
print('Figure 5 individual panels:', figure05_panel_files)
'''


FIGURE6_PANELS = r'''state_6a = prepare_variant('6a')
group06, model06 = state_6a['group'], state_6a['model']
figure06_panel_files = {}
with plt.rc_context(STYLE):
    panel06_A_fig, panel06_A_ax = draw_psychometric_panel(
        group06, model06, 'control', figsize=(80*MM, 80*MM))
    panel06_B_fig, panel06_B_ax = draw_chronometric_panel(
        group06, model06, 'control', figsize=(120*MM, 80*MM))
    panel06_C_fig, panel06_C_ax = draw_psychometric_panel(
        group06, model06, 'pulse', figsize=(80*MM, 80*MM))
    panel06_D_fig, panel06_D_ax = draw_chronometric_panel(
        group06, model06, 'pulse', figsize=(120*MM, 80*MM))
    panel06_legend_fig, panel06_legend_ax = plt.subplots(figsize=(180*MM, 34*MM))
    panel06_legend_ax.set_axis_off()
    panel06_legend_ax.legend(handles=legend_handles(False), loc='center', ncol=3,
                             frameon=False, fontsize=9, columnspacing=1.3,
                             handletextpad=.55)
for letter, fig in {'A': panel06_A_fig, 'B': panel06_B_fig,
                    'C': panel06_C_fig, 'D': panel06_D_fig,
                    'legend': panel06_legend_fig}.items():
    figure06_panel_files[letter] = save_editable_panel(fig, 'figure06', f'figure06_{letter}')
    plt.close(fig)
print('Figure 6 individual panels:', figure06_panel_files)
'''


SVG_COLLECTION = r'''EDITABLE_SVG_ROOT = PDF_LAYOUT_OUTPUT / 'editable_panel_svg_sets'
EDITABLE_SVG_ROOT.mkdir(parents=True, exist_ok=True)

for collection_index in range(1, 1000):
    editable_svg_dir = EDITABLE_SVG_ROOT / f'set_v{collection_index:03d}'
    try:
        editable_svg_dir.mkdir(exist_ok=False)
        break
    except FileExistsError:
        continue
else:
    raise RuntimeError(f'No free editable SVG collection directory under {EDITABLE_SVG_ROOT}')

svg_sources = {}
for figure_number, panel_files in [
    (1, figure01_panel_files), (2, figure02_panel_files),
    (3, figure03_panel_files), (4, figure04_panel_files),
    (5, figure05_panel_files), (6, figure06_panel_files),
]:
    for panel_name, paths in panel_files.items():
        editable_name = f'figure{figure_number:02d}_{panel_name}.svg'
        svg_sources[editable_name] = Path(paths['svg'])

manifest_files = []
for editable_name, source_svg in svg_sources.items():
    if not source_svg.is_file():
        raise FileNotFoundError(source_svg)
    editable_path = editable_svg_dir / editable_name
    shutil.copy2(source_svg, editable_path)
    manifest_files.append({
        'editable_file': editable_name,
        'source_svg': str(source_svg.relative_to(ROOT)),
    })

manifest = {
    'source_notebook': 'notebooks/paper_figures/selected_figures_pdf_layout.ipynb',
    'source_pdf': str(SOURCE_PDF.relative_to(ROOT)),
    'source_pdf_sha256': SOURCE_PDF_SHA256,
    'typography_points': {
        'tick_labels': PUBLICATION_TICK_SIZE,
        'axis_labels': PUBLICATION_AXIS_LABEL_SIZE,
        'plot_notes_minimum': PUBLICATION_NOTE_SIZE,
    },
    'files': manifest_files,
}
(editable_svg_dir / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
(editable_svg_dir / 'README.txt').write_text(
    'Editable SVG copies for every individual panel in the six unique figure pages.\n'
    'These files are isolated from notebook exports, so manual edits will not be overwritten.\n'
    'Typography: 9-pt tick labels, 10-pt axis labels, and plot notes at least 9 pt.\n'
    'Rerunning the collection cell creates a new set_vNNN directory.\n'
)

print(f'Editable panel SVG collection ({len(svg_sources)} files):', editable_svg_dir)
for editable_name in svg_sources:
    print(' -', editable_svg_dir / editable_name)
'''


FIGURE1 = r'''task_image = plt.imread(TASK_ILLUSTRATION)

def draw_task_timeline(ax):
    ax.set_axis_off(); ax.set(xlim=(0, 10), ylim=(0, 1.2)); y = .72
    ax.annotate('', xy=(9.4, y), xytext=(.7, y),
                arrowprops=dict(arrowstyle='->', lw=.7, color='.25'))
    for x, label, align in [(1., 'motion\nonset', 'left'),
                            (3.8, '0.3 s minimum\nviewing', 'center'),
                            (8.6, '5 s analysis\ncutoff', 'center')]:
        ax.plot([x, x], [y-.12, y+.12], color='.25', lw=.7)
        ax.text(x, y-.23, label, ha=align, va='top', fontsize=5.8)

with plt.rc_context(STYLE):
    figure01 = plt.figure(figsize=PAGE_SIZE)
    task_ax = figure01.add_axes(pdf_rect(91.675, 226.29, 224.02, 300.02))
    task_ax.imshow(task_image); task_ax.set_axis_off()
    before = artist_snapshot(figure01)
    draw_task_timeline(figure01.add_axes(pdf_rect(38.733, 250.31, 357.63, 61.327)))
    scale_new_artists(figure01, before, .78)
    box_b = pdf_rect(60.621, 35.139, 313.85, 210.49)
    before = artist_snapshot(figure01)
    ax_b = figure01.add_axes(mapped_rect(box_b, [.03836, .20085, .94933, .68109])); draw_B(ax_b)
    scale_new_artists(figure01, before, .684)
    box_c = pdf_rect(388.06, 257.07, 238.46, 238.46)
    before = artist_snapshot(figure01)
    ax_c = figure01.add_axes(mapped_rect(box_c, [.21338, .18259, .73741, .71008])); draw_C(ax_c)
    scale_new_artists(figure01, before, .677)
    box_d = pdf_rect(374.48, 20.213, 291.13, 225.42)
    before = artist_snapshot(figure01)
    ax_d = figure01.add_axes(mapped_rect(box_d, [.16376, .18259, .80350, .71008])); draw_D(ax_d)
    scale_new_artists(figure01, before, .635)

figure01_files = save_pdf_layout(figure01, 'figure01_task_behavior')
display(figure01); print(figure01_files)
'''


FIGURE2 = r'''with plt.rc_context(STYLE):
    figure02 = plt.figure(figsize=PAGE_SIZE)
    box_a = pdf_rect(108.57, 192.51, 633.84, 324.)
    before = artist_snapshot(figure02)
    x, y = mapped_point(box_a, .06, .98)
    figure02.text(x, y, 'Candidate decision rules', ha='left', va='top', fontsize=10)
    draw_A(figure02, left=box_a[0]+.15*box_a[2], right=box_a[0]+.985*box_a[2],
           bottom=box_a[1]+.22*box_a[3], top=box_a[1]+.78*box_a[3],
           description_y=box_a[1]+.09*box_a[3])
    x, y = mapped_point(box_a, .15, .02)
    figure02.text(x, y, MODEL_ABBREVIATION_NOTE + ' Illustrative trajectories; scales normalized separately.',
                  fontsize=6.2, color='.35')
    scale_new_artists(figure02, before, .660)
    box_b = pdf_rect(108.57, 23.494, 633.6, 183.03)
    before = artist_snapshot(figure02)
    x, y = mapped_point(box_b, .06, .98)
    figure02.text(x, y, 'Tested model implementations', ha='left', va='top', fontsize=10)
    draw_B(figure02, table_rect=mapped_rect(box_b, [.06, .16, .92, .64]))
    x, y = mapped_point(box_b, .06, .05)
    figure02.text(x, y, MODEL_ABBREVIATION_NOTE, fontsize=6.2, color='.35')
    scale_new_artists(figure02, before, .660)

figure02_files = save_pdf_layout(figure02, 'figure02_candidate_models')
display(figure02); print(figure02_files)
'''


FIGURE3 = r'''with plt.rc_context(STYLE):
    figure03 = plt.figure(figsize=PAGE_SIZE)
    box_a = pdf_rect(114.10, 271.53, 324.51, 234.16)
    before = artist_snapshot(figure03)
    ax_a = figure03.add_axes(mapped_rect(box_a, [.09623, .10944, .89432, .80769])); draw_panel_A(ax_a, letter='A')
    scale_new_artists(figure03, before, .543)
    box_b = pdf_rect(480., 260.89, 316.8, 244.8)
    before = artist_snapshot(figure03)
    ax_b = figure03.add_axes(mapped_rect(box_b, [.13903, .10944, .74518, .75683])); draw_panel_B_dual(ax_b, metric='bits', letter='B')
    scale_new_artists(figure03, before, .530)
    box_c = pdf_rect(86.588, 41.411, 467.09, 227.06)
    before = artist_snapshot(figure03)
    ax_c1 = figure03.add_axes(mapped_rect(box_c, [.06799, .10944, .43019, .80769]))
    ax_c2 = figure03.add_axes(mapped_rect(box_c, [.56393, .10944, .43019, .80769])); draw_panel_C(ax_c1, ax_c2, letter='C')
    scale_new_artists(figure03, before, .487)
    box_d = pdf_rect(566.94, 37.035, 252., 223.85)
    before = artist_snapshot(figure03)
    ax_d = figure03.add_axes(mapped_rect(box_d, [.17995, .19456, .65720, .69371]))
    cax_d = figure03.add_axes(mapped_rect(box_d, [.85687, .19290, .03302, .69704])); draw_panel_D(ax_d, fig=figure03, cax=cax_d, letter='D')
    scale_new_artists(figure03, before, .497)

figure03_files = save_pdf_layout(figure03, 'figure03_control_model_evidence')
display(figure03); print(figure03_files)
'''


FIGURE4 = r'''with plt.rc_context(STYLE):
    figure04 = plt.figure(figsize=PAGE_SIZE)
    box_a = pdf_rect(92.444, 261.65, 259.5, 250.5)
    before = artist_snapshot(figure04)
    ax_a = figure04.add_axes(mapped_rect(box_a, [.12679, .11478, .86075, .79831])); draw_A(ax_a, letter='A')
    # Match the source panel's scaled xlabel clearance at the row boundary.
    ax_a.xaxis.labelpad = 0
    scale_new_artists(figure04, before, .572)
    box_b = pdf_rect(352.62, 276.36, 432.32, 240.58)
    before = artist_snapshot(figure04)
    ax_b1 = figure04.add_axes(mapped_rect(box_b, [.10774, .06660, .39642, .73109]))
    ax_b2 = figure04.add_axes(mapped_rect(box_b, [.59652, .06660, .39642, .73109])); draw_B([ax_b1, ax_b2], letter='B')
    x, y = mapped_point(box_b, .08, .99)
    figure04.text(x, y, 'Paired pulse psychometric parameters', fontsize=8.5, ha='left', va='top')
    scale_new_artists(figure04, before, .540)
    box_c = pdf_rect(99.569, 11.153, 318.75, 250.5)
    before = artist_snapshot(figure04)
    ax_c = figure04.add_axes(mapped_rect(box_c, [.14189, .11478, .84803, .79831])); draw_C(ax_c, letter='C')
    # The source standalone panel reserves more title clearance than the bare
    # axes rectangle. Reproduce that placement without changing draw_C.
    ax_c.title.set_y(1.10)
    scale_new_artists(figure04, before, .569)
    box_d = pdf_rect(425.44, 11.153, 363., 250.5)
    before = artist_snapshot(figure04)
    ax_d = figure04.add_axes(mapped_rect(box_d, [.12415, .11478, .86702, .79831])); draw_D(ax_d, letter='D')
    ax_d.title.set_y(1.10)
    scale_new_artists(figure04, before, .567)

figure04_files = save_pdf_layout(figure04, 'figure04_pulse_effects')
display(figure04); print(figure04_files)
'''


FIGURE5 = r'''with plt.rc_context(STYLE):
    figure05 = plt.figure(figsize=PAGE_SIZE)
    box_a = pdf_rect(96.132, 88.5, 250.5, 363.)
    before = artist_snapshot(figure05)
    ax_a = figure05.add_axes(mapped_rect(box_a, [.06471, .00882, .92238, .90592])); draw_all_trial_schematic(ax_a, letter='A')
    scale_new_artists(figure05, before, .573)
    box_b = pdf_rect(360.75, 18.397, 533.25, 514.5)
    before = artist_snapshot(figure05)
    axes_b, figure05_table = draw_all_trial_model_score(figure05, box_b, all_scores, None)
    scale_new_artists(figure05, before, .556)

figure05_files = save_pdf_layout(figure05, 'figure05_all_trial_model_lineage')
display(figure05); print(figure05_files)
'''


FIGURE6 = r'''state_6a = prepare_variant('6a')
group06, model06 = state_6a['group'], state_6a['model']

def add_figure06_axis(fig, box, column, metric):
    before = artist_snapshot(fig)
    ax = fig.add_axes(mapped_rect(box, [.18, .22, .79, .66]))
    plot_axis(ax, group06, model06, column, metric)
    n_mice = int(group06[(group06.family == 'data') & (group06.column == column)].n_mice.max())
    title = 'Control trials' if column == 'control' else 'Pulse trials (timing collapsed)'
    ax.set_title(f'{title} ({n_mice} mice)', loc='left', fontsize=7.7)
    if metric == 'p':
        ax.set_ylabel('P(right response)')
    else:
        values = group06[group06.family.isin(['data', model06])]
        low = max(.25, float((values.rt-values.sem_rt.fillna(0)).min())-.08)
        high = float((values.rt+values.sem_rt.fillna(0)).max())+.12
        ax.set_ylim(low, high); ax.set_ylabel('Mean RT, all responses (s)')
    source_width_mm = 80 if metric == 'p' else 120
    scale_new_artists(fig, before, box[2] * 180 / source_width_mm)
    return ax

with plt.rc_context(STYLE):
    figure06 = plt.figure(figsize=PAGE_SIZE)
    ax_control_choice = add_figure06_axis(figure06, pdf_rect(95.559, 270., 231., 208.5), 'control', 'p')
    ax_control_rt = add_figure06_axis(figure06, pdf_rect(351.35, 270., 324.75, 208.5), 'control', 'rt')
    ax_pulse_choice = add_figure06_axis(figure06, pdf_rect(95.559, 45.044, 231., 208.5), 'pulse', 'p')
    ax_pulse_rt = add_figure06_axis(figure06, pdf_rect(351.35, 45.044, 324.75, 208.5), 'pulse', 'rt')
    before = artist_snapshot(figure06)
    figure06.legend(handles=legend_handles(False), loc='lower left',
        bbox_to_anchor=(137.97/960, 7.7601/540, 426.75/960, 37.284/540),
        mode='expand', ncol=4, fontsize=5.7, frameon=False,
        columnspacing=1.0, borderaxespad=0)
    scale_new_artists(figure06, before, .55)

figure06_files = save_pdf_layout(figure06, 'figure06_control_pulse_model_fits')
display(figure06); print(figure06_files)
'''


def build_notebook() -> dict:
    cells = [
        markdown(
            "# Selected paper figures — PDF layout, native subplot formatting\n\n"
            "`Figures (1).pdf` supplies page placement only. Its first two pages are "
            "duplicates, so this notebook generates six unique figures. Every scientific "
            "panel is drawn from copied standalone panel code in the existing notebooks; "
            "no source composite function or rendered complete figure is imported. Figure 1's "
            "task illustration is the sole PDF-derived raster asset.\n"
        ),
        code(COMMON),
        markdown(
            "## Editing rule\n\nEdit a page's axes rectangles or its copied individual "
            "panel function directly. Each source panel's own `STYLE`, labels, legends, and "
            "plotting parameters are retained; there is no shared restyling layer.\n"
        ),
        markdown("## Figure 1 — task and control-trial behavior\n"),
        code(source_cell("figure01_task_behavior.ipynb", 1)),
        code(source_cell("figure01_task_behavior.ipynb", 3)),
        code(source_cell("figure01_task_behavior.ipynb", 5)),
        code(definitions_only("figure01_task_behavior.ipynb", 7, "if 'fig_A' in globals():")),
        code(definitions_only("figure01_task_behavior.ipynb", 9, "if 'fig_B' in globals():")),
        code(definitions_only("figure01_task_behavior.ipynb", 11, "if 'fig_C' in globals():")),
        code(definitions_only("figure01_task_behavior.ipynb", 13, "if 'fig_D' in globals():")),
        markdown("### Individual Figure 1 panels\n"),
        code(FIGURE1_PANELS),
        code(FIGURE1),
        markdown("## Figure 2 — candidate decision models\n"),
        code(source_cell("figure02_control_models.ipynb", 1)),
        code(source_cell("figure02_control_models.ipynb", 3)),
        code(definitions_only("figure02_control_models.ipynb", 5, "if 'fig_A' in globals():")),
        code(definitions_only("figure02_control_models.ipynb", 7, "if 'fig_B' in globals():")),
        markdown("### Individual Figure 2 panels\n"),
        code(FIGURE2_PANELS),
        code(FIGURE2),
        markdown("## Figure 3 — control-model evidence\n"),
        code(source_cell("figure03_control_results.ipynb", 1)),
        code(source_cell("figure03_control_results.ipynb", 3)),
        code(definitions_only("figure03_control_results.ipynb", 5, "panel_A_fig")),
        code(definitions_only("figure03_control_results.ipynb", 7, "panel_B1_fig")),
        code(definitions_only("figure03_control_results.ipynb", 9, "panel_C_fig")),
        code(definitions_only("figure03_control_results.ipynb", 11, "panel_D_fig")),
        markdown("### Individual Figure 3 panels\n"),
        code(FIGURE3_PANELS),
        code(FIGURE3),
        markdown("## Figure 4 — behavioral pulse effects\n"),
        code(source_cell("figure04_pulse_effects.ipynb", 1)),
        code(source_cell("figure04_pulse_effects.ipynb", 3)),
        code(definitions_only("figure04_pulse_effects.ipynb", 5, "panel_A_fig")),
        code(definitions_only("figure04_pulse_effects.ipynb", 7, "panel_B_fig")),
        code(definitions_only("figure04_pulse_effects.ipynb", 9, "panel_C_fig")),
        code(definitions_only("figure04_pulse_effects.ipynb", 11, "panel_D_fig")),
        markdown("### Individual Figure 4 panels\n"),
        code(FIGURE4_PANELS),
        code(FIGURE4),
        markdown("## Figure 5 — all-trial model lineage and scores\n"),
        code(source_cell("figure05_model_comparison_alternatives.ipynb", 1)),
        code(source_cell("figure05_model_comparison_alternatives.ipynb", 3)),
        code(definitions_only("figure05_model_comparison_alternatives.ipynb", 9, "panel_5B_A_fig")),
        code(figure05_lineage_draw_code() + "\n\n" + FIGURE05_SCORE_DRAW),
        markdown("### Individual Figure 5 panels\n"),
        code(FIGURE5_PANELS),
        code(FIGURE5),
        markdown("## Figure 6 — control and timing-collapsed pulse fits\n"),
        code(source_cell("figure06_two_column_playground.ipynb", 1)),
        code(figure06_individual_code()),
        markdown("### Individual Figure 6 panels and shared legend\n"),
        code(FIGURE6_PANELS),
        code(FIGURE6),
        markdown(
            "## Collect all editable individual-panel SVGs\n\n"
            "Run this after the individual panel cells. It copies the exact standalone "
            "SVGs produced in the current notebook run into one new, non-overwriting "
            "`set_vNNN` folder. "
            "The copies have stable descriptive names and can be edited independently.\n"
        ),
        code(SVG_COLLECTION),
    ]
    return {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "src (3.12.12)", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.12.12"},
            "paper_figure_architecture": "pdf-layout-from-standalone-panel-code",
        },
        "nbformat": 4, "nbformat_minor": 5,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    if OUTPUT.exists() and not args.force:
        raise FileExistsError(f"Refusing to overwrite manually editable notebook: {OUTPUT}")
    OUTPUT.write_text(json.dumps(build_notebook(), indent=1, ensure_ascii=False) + "\n")
    print(OUTPUT)


if __name__ == "__main__":
    main()
