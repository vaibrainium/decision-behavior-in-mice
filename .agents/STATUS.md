# Status
Last updated: 2026-12-27 by Codex

## Current focus
Comment 7 RT-floor check is complete. The fixed Figure 5 model predicts about one exact-floor response per simulated run, all from DBM12, and underpredicts the immediately-above-floor bin overall. Results and native trial-file manifest are in `dissemination/comment7_rt_floor_2026-12-25/v001/`.
Comment 6 is complete. All 2,100 reduced-coherence refits passed audit. After excluding ±100% trials, Power UGM ranked first and the original winner ranked eighth, with a small paired score gap that varied across mice. Results are in `dissemination/comment6_full_coherence_2026-12-25/v001/`.
Comment 5 matched predictive checks are complete. Both Figure 5 models miss observed pulse onset and persistence effects. The refitted zero-leak model has lower six-bin normalized persistence RMSE and a weaker late reversal. Results are in `dissemination/comment5_predictive_check_2026-12-25/v001/`.
Figure 5 six-family model recovery is complete. All 720 primary fits and 98 profile fits passed validation. The generating family won 41/120 held-out comparisons, including 6/20 for the Figure 5 winner. The two PSUIM10 profiles show held-out ambiguity in leak for Power L+U and urgency for Power UGM. Final outputs are in `dissemination/figure5_model_recovery_2026-12-22/v002/`.
The Figure 5 winner pulse-weight extension is complete. Neither a shared pulse weight (−0.000032 bits/trial, BCa −0.001068–0.001029) nor timing-specific weights (−0.000767, −0.001566–0.000360) improve held-out prediction. Out-of-fold pulse-bias gaps shrink only ~0.6–0.7 pp and remain ~5.9 pp; full-data weights cluster near one and are fold-unstable. Final machine-readable outputs and figure: `dissemination/power_lu_pulse_weight_2026-12-22/v005/`. Report: `reports/2026-12-22-power-pulse-weight-results.md`.

Reviewer-comment-2 fast-error analysis is active. The exact 14,014 Figure 3 controls have been analyzed; the simulator now retains explicit evidence/guess branch labels without changing outcomes; and matched Z0/Z1 fitting plus 200-repetition simulations are ready for Hyak. Local PSUIM10 fit/simulation smoke tests and a ten-mouse end-to-end aggregation/figure smoke test pass. Production checkpoint and commands: `dissemination/fast_error_2026-12-22/v001/RUN_ON_HYAK.md`. Plan: `plans/2026-12-22-fast-error-reviewer2.md`.

Figure 1C–D now use the exact 14,014 original DDM control IDs, with archived choices/RTs asserted before plotting. Corrected non-overwriting export: `notebook_exports/figure01/full_figure/run_v003/`; the complete publication-facing editable SVG collection is `notebook_exports/selected_figures_pdf_layout/editable_panel_svg_sets/set_v009/` (21 SVGs, Figure 1 updated and Figures 2–6 preserved from `set_v008`). Report: `reports/2026-12-21-figure1-control-population.md`.

Matched no-pulse zero-versus-free leak comparison is complete. Free leak improves equal-mouse held-out score by 0.00520 bits/trial (paired BCa 95% CI 0.00128–0.01155), with 7/10 mice favoring it; however, a paired-*t* sensitivity interval crosses zero and four full-data leak estimates are effectively zero. Interpret as a modest cohort-average predictive advantage with weak per-mouse identification near λ=0, not clean mechanistic separation. Figure 5 winner taus have median 0.864 s (range 0.674–7.711); neither archived model reproduces Figure 4E's time course. Report: `reports/2026-12-22-no-pulse-leak-results.md`.

Figure 6 model-data discrepancy uncertainty is complete. The selected all-trial model underpredicts the directional pulse-choice effect by 6.30 percentage points (mouse-level 95% BCa CI 2.06 to 10.47), whereas pulse RT (+3.88 ms, CI -45.17 to 45.33) and control RT (+26.80 ms, CI -7.82 to 59.40) do not show a consistent signed error. Report: `reports/2026-12-13-figure6-model-data-uncertainty.md`.

Joint Figure 5 ranking uncertainty is complete. The stored equal-mouse advantage of `power_leak_urgency` over `power_ugm` is +0.000725 bits/trial, but the paired mouse-level 95% BCa CI includes zero; fixed-fit rescoring retains the leader in 4/5 seeds. Present it as the point-score leader, not a reliably separated mechanism. Report: `reports/2026-12-13-joint-ranking-uncertainty.md`.

The all-trial nominal-coherence pulse-weight extension is ready for author-run Hyak fits. Shared and early/middle/late weights on normalized nominal coherence + leak/urgency without `s_v` are exactly nested at unit weights; seven focused tests and a real-data likelihood smoke check pass. The versioned table has 120 unique tasks and no jobs were submitted. Report: `reports/2026-12-12-all-trial-nominal-pulse-weight-setup.md`.

The nonlinear nominal-coherence fit extension is complete. All 480 fits passed audit. No new all-trial candidate displaced `power_leak_urgency`; `pulse_nominal_norm_leak_urgency_no_sv` is effectively tied with but does not beat `pulse_norm_ugm_no_sv` under equal-mouse Figure 5 bits/trial, and still captures only about 20% of the observed pulse-timing slope. Keep current main winners and move the extension to supplementary comparison. Report: `reports/2026-12-12-nominal-nonlinear-domain-results.md`.

Urgency/UGM terminology is now fixed for the next Figure 5 and Methods revision: UGM is a constrained short-memory leak-plus-urgency variant, not a fundamentally separate decision rule. Active presentation should distinguish decision rule, leak, and time-dependent urgency gain, while retaining separate fitted-candidate names because their constraints change predictions and scores. Report: `reports/2026-12-11-urgency-ugm-naming.md`.

Captions for the current six-page `Figures draft.pdf` and a provenance-checked Methods draft are complete, with a combined editable Word export at `figure_captions_and_methods_draft_2026-12-08.docx`. Figure 6 is captioned as four panels (A–D); Figure 5 bits/trial is explicitly distinguished from choice-only information gain; Figure 6 is labeled a descriptive full-fit check rather than held-out validation. Missing animal, ethics, acquisition, availability, and frozen software details remain explicit author placeholders. Report: `reports/2026-12-08-figure-captions-methods-draft.md`.

Figure 6's legend is now complete and unclipped: it identifies all three data conditions, dotted observed-RT connections, SEM bars/ribbons, and control/pulse model predictions. The verified standalone source is `figure06_legend_v010.svg`, and the latest editable collection is `editable_panel_svg_sets/set_v008/`. Report: `reports/2026-12-08-figure6-legend-completion.md`.

Figure 5B has been redesigned as a compact 42-candidate model-lineage panel with aligned held-out bits/trial and BIC columns, following the author's supplied reference. Each family label now enters its lineage with a straight horizontal leader before any vertical branching; the winner is traced in black, BIC ticks use compact thousands labels, and the latest editable collection is `editable_panel_svg_sets/set_v008/`. Report: `reports/2026-12-07-figure5b-model-score-redesign.md`.

The selected-figures notebook now applies the requested typography to quantitative panels across Figures 1–6: 9-pt tick labels, 10-pt axis labels, and plot annotations at least 9 pt. Figure-level schematic prose is intentionally excluded from this plot rule to preserve the supplied layouts. All 44 cells execute, and the current one-folder editable collection is `editable_panel_svg_sets/set_v008/` (20 panels plus the Figure 6 legend).

The author's seven-page `Figures (1).pdf` selection is represented by six unique pages in `notebooks/paper_figures/selected_figures_pdf_layout.ipynb` (pages 1–2 were duplicates). The PDF is used only as a layout map: every scientific panel is regenerated from individual subplot setup/data/draw code, with no source composite calls or completed-figure imports. Each constituent panel is also exported independently. The final cell gathers 20 panel SVGs plus Figure 6's shared legend into a non-overwriting `editable_panel_svg_sets/set_vNNN/` folder; the verified collection is `set_v008`. Report: `reports/2026-12-06-selected-figures-pdf-layout.md`.

Figure 5 now has a separate exploratory notebook with a 19-model fitted-`sᵥ` core heatmap, a grouped 23-model non-core panel, and a compact family comparison that includes the overall `power_leak_urgency` winner. Canonical Figure 5 remains unchanged pending author selection. Report: `reports/2026-12-04-figure5-family-alternatives.md`.

Figure-notebook migration is active. Figures 2–5 now render/export standalone notebook-native panels before assembling their final composites; they no longer import completed artwork or crop a full figure. Figures 6–7 remain on the older snapshot/crop scaffolding and are the next migration targets. Plan: `plans/2026-11-28-figure-by-figure-review.md`.

Figure 2 control-model nomenclature is standardized across active presentation sources: ACC-ME, RF-ME, ED-ME, ACC-Coh and ED-Coh. Internal IDs and archived artifacts remain unchanged and are translated through `scripts/paper/model_labels.py`. Report: `reports/2026-11-30-model-nomenclature.md`.

Sequential figure review is active on branch `figure-review-2026-11-28`, beginning with Figure 1. One manually editable notebook now exists for every main figure in `notebooks/paper_figures/`. The suite includes 28 independent subfigure export cells: live panels save editable-text SVG plus directly rendered 600-dpi PNG; Figure 3 preserves its native SVG/PNG assembly artifacts. All seven executed successfully without refitting decision models. Reports: `reports/2026-11-28-individual-panel-exports.md` and `reports/2026-11-28-all-figure-notebooks.md`. Plan: `plans/2026-11-28-figure-by-figure-review.md`.

Figure-by-figure review will now use the author-approved framework in `reports/2026-11-28-figure-review-framework.md`: descriptive logistic fits only for behavioral psychometrics; direct model predictions for DDM panels; fit-domain-specific winners; explicit N/filtering; temporal attenuation without uniquely claiming leak; and unresolved pulse mismatch shown as a model constraint.

Transient-channel test is complete and fails strict A and exploratory A2. Total held-out delta NLL is -1.72, 0/10 mice reliably improve, cohort median is +0.004 (p=1.0), and PSUIM6/7 early residuals are unchanged. Control choice excess improves, but the transient is not stable across folds. Retain normalized UGM/no-sv and leave Figure 6/7 winner panels unchanged. Report: `reports/2026-11-28-transient-channel-results.md`.

Choice–RT Pareto sweep is complete. Moderate choice weighting does not rescue the Figure 7 timing mismatch; choice-only partly steepens onset primacy only by destroying RT/nonresponse adequacy. Retain the weight-1 Figure 6B/7B model. Final previews: `choice_rt_pareto_preview_2026-11-27_v3/` and `choice_weight_figure7_preview_2026-11-27_v5/`. Report: `reports/2026-11-27-choice-rt-pareto-results.md`.

Figure 7 simulated pulse-check alternatives are ready: **7A** uses the Figure 6a all-trial `power_leak_urgency` winner and **7B** uses the Figure 6b pulse-only `pulse_norm_ugm_no_sv` winner. Current previews are `figure7_7a_simulated_pulse_checks_2026-11-25_v3/` and `figure7_7b_simulated_pulse_checks_2026-11-25_v3/`. Fixed-parameter predictions are compared with choice shifts, onset-stage influence and dilution-adjusted persistence. 7B is closer on all three, but still underpredicts pulse-shift magnitude and primacy. Report: `reports/2026-11-25-figure7-simulated-pulse-checks.md`.

Eight current previews are indexed at `dissemination/paper_accumulation/draft_2026-11-15/eight_figure_review_2026-11-25/README.md`: Figures 1–4, 5a pulse-only, 5b all-trial, 6a all-trial and 6b pulse-only. DDM/model-fit psychometrics in Figure 3 and Figure 6 now use direct saved model points joined across tested coherences, with no logistic display smoothing. Report: `reports/2026-11-25-direct-model-points-eight-figure-review.md`.

Figure 6 alternatives are now explicitly named: **6a** = best all-trial model (`figure6a_direct_model_points_2026-11-25/`) and **6b** = best pulse-only model (`figure6b_direct_model_points_2026-11-25/`). These are alternative versions, not panels. Figure review index updated.

Best pulse-only model-on-data analysis shows `pulse_norm_ugm_no_sv` on matched choice and mean-RT summaries; controls are explicitly predicted rather than fitted. Report: `reports/2026-11-25-best-pulse-only-model-fit-preview.md`.

Best all-trial model-on-data preview ready at `dissemination/paper_accumulation/draft_2026-11-15/best_all_trial_model_fit_2026-11-25/`. It overlays saved full-fit `power_leak_urgency` predictions on matched control/early/middle/late choice and mean-RT summaries; no refit or new simulation. Report: `reports/2026-11-25-best-all-trial-model-fit-preview.md`.

Figure 5 bits/trial-ranked alternative ready at `dissemination/paper_accumulation/draft_2026-11-15/figure5_bits_ranked_2026-11-25/`. Normalized UGM/no-sv remains first; BIC still favors linear leak with drift variability. Original NLL preview retained. Report: `reports/2026-11-25-figure5-bits-ranking.md`.

Informed-guess family (Molano-Mazón action initiation) scored 2026-11-25: fails A and A2 (residual shrinks only 18-24%); norm UGM no sv stays the best pulse model (report reports/2026-11-25-informed-guess-criteria.md). Lit follow-ups 2026-11-24 (Claude): spine Brunton citation narrowed (D011). Fig 4D exponential calibrated: not a leak estimate. Report reports/2026-11-24-lit-followups-results.md; informed-guess profile and recovery in reports/2026-11-24-informed-guess-profile.md.

Current Figures 1–6 compiled into two six-page review packets at `dissemination/paper_accumulation/draft_2026-11-15/figure_compilation_2026-11-24/`. Packets differ only in Figure 3 LL+BIC versus bits+BIC; Figures 5/6 remain provisional. Report: `reports/2026-11-24-current-figure-compilation.md`.

Choice-misfit follow-up (2026-11-20, Claude): Neither primacy (pw-fits-criteria-a) nor a joint pulse weight (pulse-weight-joint-criteria) absorbs the PSUIM6/7 early low-coherence residual; session confound ruled out. Per author's stopping rule this is reported as a mouse-specific deviation once the rig check is accepted; next 4i.

The pulse-onset diagnosis localizes the strongest mismatch to excess directional sensitivity in PSUIM6/7. Reweighting the same Figure 4C regression gives −2.39 versus −5.40 under trial weighting. Full review, diagnostic tables and literature at dissemination/paper_accumulation/draft_2026-11-15/pulse_onset_diagnosis_2026-11-19_final/REVIEW.md. Report reports/2026-11-19-pulse-onset-diagnosis.md.

Pulse-only model primacy comparison complete: pulse_model_primacy_2026-11-18/. All22 fixed models,2 seeds, exact Figure4C selection/readout. NormalizedUGM/no sv closest in both seeds but slope−0.73 versus data−5.40/stage; matched6 ranking differs and observed slope inconclusive. No decision-model refits;440 simulations/88 readout fits checked. Figure4 remains final unchanged. Report: reports/2026-11-18-pulse-model-primacy.md.

Pulse-only effect ranking checked: normalizedUGM/no sv predicts largest0.3–1.2s cohort pulse effect5.99pp; data5.48pp; power+leak closest mean5.23pp. Distinct from overall likelihood/individual adequacy. Report: reports/2026-11-18-pulse-only-effect-magnitude.md.

Pulse-only Figure3-style held-out bits calculated: pulse_only_bits_2026-11-18/. Normalized UGM without sv wins, equal-mouse mean−1.540348bits/trial. All22/10 mice, matched counts verified; pooled scores separate and lower ranks differ from summedNLL. No fits/tests. Report: reports/2026-11-18-pulse-only-bits.md.

Tentative Figure6 ready: figure6_pulse_fits_2026-11-18/. Predictive/BIC pulse-only winners, psychometrics + mean RT in early/middle/late columns; combined and individual views. Saved full-fit predictions, no new decision fits/simulations; display curves only. Support/SEM verified; author review pending. Figure5 discussion deferred. Report: reports/2026-11-18-figure6-pulse-fits.md.

Figure5 opening preview ready: figure5_opening_2026-11-18_v2. A conceptual pulse-only model components; B all22 existing pulse-only held-out NLL/BIC values with distinct winners. Source equality verified, no fits. Author review pending. Report: reports/2026-11-18-figure5-opening-preview.md. Figure4 final unchanged.

Figure5 review begins with author-restricted pulse-only fitted accumulation models. Existing held-out winner pulse_norm_ugm_no_sv; BIC winner pulse_linear_leak. Joint/control-only winners excluded from this figure scope. See reports/2026-11-18-figure5-pulse-only-scope.md. Figure4 final unchanged.

Figure 4 FINAL: dissemination/paper_accumulation/draft_2026-11-15/figure4_final_2026-11-18/. Exact approved v13 artwork: compact D, connected black observations, blue exponential. Caption/Methods reconciled; tests and reproduction pass. Analysis commits split by purpose; finalization report reports commit chain. Earlier entries below are historical. Report: reports/2026-11-18-figure4-finalization.md.

Current Figure4 v13: compensated panel narrowed, observed points connected; saved exponential/intervals retained. All v12 source files verified byte-identical; layout inspected. Report: reports/2026-11-18-figure4-compact-connected.md.

Current Figure4 v12 overlays saved exponential on compensated pulse panel D (historical E). Physical mean pulse-to-response axis; A–C pixels/data unchanged. No refits. Report: reports/2026-11-18-figure4-exponential-overlay.md.

Standalone exponential preview completed for PDF page-9 compensated pulse influence: pulse_exponential_preview_2026-11-18/. Descriptive tau1.11s, bootstrap95%0.45–3.73s,7/600 boundary fits. Not intrinsic forgetting constant; current Figure4 v10 unchanged. Report: reports/2026-11-18-pulse-exponential-preview.md.

Author clarification supersedes v11: current Figure 4 restored to v10 A–D, compensated D retained. Model-free E was assistant misunderstanding and is not selected. Exponential analysis recorded as separate draft, exact target/placement deferred; previous accuracy-versus-RT exponential artwork preserved as reference only, no new fits. See reports/2026-11-18-exponential-separate-draft.md.

Current Figure 4 v11 adds requested model-free E alongside compensated D; A–C preserved. Saved per-mouse mean/SEM verified; existing 12-test Holm results retained. No new fits/tests; ROC excluded. Report: reports/2026-11-18-figure4-model-free.md.

Latest author correction implemented: figure4_revision_2026-11-18_v10 keeps A–C and compensated pulse influence as D; removes separate directional panel. Congruency ROC excluded. A–C pixels and compensated source verified unchanged. Report: reports/2026-11-18-figure4-compensated-only.md. Earlier choices below superseded.

Current Figure 4: figure4_revision_2026-11-18_v8. Author-approved PDF sequence adopted: A–C preserved, D directional post-pulse persistence, E unchanged dilution readout. Assignment contrast now supplementary; full decomposition/support and interaction backup retained. Caption/Results/Methods aligned for this sequence. No refits or tests. See reports/2026-11-18-figure4-persistence-sequence.md. Earlier entries below are historical.

Supplied Huk–Shadlen PDF reviewed for adoption (author clarified this is not a renewed correctness audit). Recommend restoring a simple directional pulse-to-response persistence curve alongside current dilution-adjusted panel; onset-stage C is complementary. Individual/model-free/congruency ROC material supports supplement. Figure 4 v6 unchanged pending author placement choice. Report: reports/2026-11-19-pulse-pdf-adoption.md.

Current Figure 4 is figure4_revision_2026-11-19_v6: C now author-selected ordinal timing curve. A/B/D/E unchanged saved estimates; interaction view backup and former C supplementary draft. No refits. See reports/2026-11-19-figure4C-ordinal-timing.md. Earlier focus entries below are historical.

Direction×stage preview added from selected ordinal model: dissemination/paper_accumulation/draft_2026-11-15/pulse_time_direction_interaction_2026-11-18/all_available_10_direction_interaction.png. Full alpha slopes left+3.05,right−7.76;difference−10.80,p.0226/jackknife.0440. This is same w-time primary hypothesis, not new independent evidence. No refits; late6 support/matched6 sensitivity retained. Prior preferred w plot still selected; new interaction display awaits review.

Author prefers left/all-available ordinal time plot for a timing-panel candidate: dissemination/paper_accumulation/draft_2026-11-15/pulse_time_ordinal_2026-11-18/all_available_10.png. Selection.json/selected_caption.md record preference; late support6 of10 must remain explicit. Matched6 sensitivity retained separately/inconclusive. No fits/tests or existing Figure4 placement changed.

Ordinal1/2/3 time-slope preview complete: dissemination/paper_accumulation/draft_2026-11-15/pulse_time_ordinal_2026-11-18/. All-available10-mouse slope−5.40/stage,cluster p.0226,jackknife.0440;matched6 all3 slope−1.72,p.4615. Same10 early/middle p.0532. Stronger result involves adding late and common-effect assumptions, not just coding; no Figure4 change. Report: reports/2026-11-18-pulse-time-ordinal.md.

Continuous actual-onset directional influence fitted: dissemination/paper_accumulation/draft_2026-11-15/pulse_time_continuous_2026-11-18/inference_v2_trial_count/. Primary slope−2.93 coherence units/100ms,cluster p.0493 but jackknife p.0903; suggestive only.21-parameter model includes common pulse-presence nuisance terms; ordinal equivalent p.0532.13 tests pass. Frequency correction bug fixed/versioned; earlier ordinal regression covariance current in observed_hessian_inference_v2_trial_count/, no fit changes. Reports: reports/2026-11-18-pulse-time-continuous.md and reports/2026-11-18-cluster-frequency-correction.md. Figure4 unchanged.

Joint notebook-shaped regression with categorical mouse offsets completed. Final: dissemination/paper_accumulation/draft_2026-11-15/pulse_time_mouse_fixed_effects_2026-11-18/observed_hessian_inference/. Restricted19,313 early/middle responses,10 mice; alpha omnibus Holm2p3.20e-5,beta.100; timing decline inconclusive. Full score-Hessian cluster inference agrees with jackknife/binomial/original-selection. Shared-effect assumptions and unequal weighting differ from per-mouse averages;10-cluster inference approximate.6 tests pass, Figure4 unchanged. Report: reports/2026-11-18-pulse-time-mouse-fixed-effects.md.

Restricted-trial per-mouse joint preview now at dissemination/paper_accumulation/draft_2026-11-15/pulse_time_restricted_preview_2026-11-18/all10_early_middle.png. Same21,725-trial fitted sensitivity,10 mice, original offset convention, mean/SEM rechecked; alpha early difference15.66 Holm p.270, middle5.77 p1; no corrected contrast passes. Same6 all-time companion retained. No refits/selection changes; see per-mouse joint report.

Trial accounting complete: original25,508 vs newer21,725,3,783 exclusions. Critically0 retained label changes: all324 scheduled-pulse/original-control disagreements are excluded. Exclusions:15 input,2264 one-direction schedule,792 no-change pulses,408 before actual/virtual end,304 additional<100ms. Sensitivity bundles post-pulse selection restrictions, not pure relabeling. Report: reports/2026-11-18-pulse-timing-trial-accounting.md; full IDs/flow at dissemination/paper_accumulation/draft_2026-11-15/pulse_timing_trial_accounting_2026-11-18/. No fits or mask choice.

Exact notebook joint model now fitted per mouse: dissemination/paper_accumulation/draft_2026-11-15/pulse_time_per_mouse_joint_2026-11-18/. Original-mask early/middle α direction contrasts9/10 positive, Holm6p=.0234/.0293; β/late inconclusive. Current scheduled/response-eligible sensitivity does not retain corrected significance; do not select original mask for p values. All20 mouse fits/580 starts and independent tests checked. Report: reports/2026-11-18-pulse-time-per-mouse-joint.md. Outputs/plots uncommitted, Figure4 unchanged.

Exact notebook population timing fit reproduced successfully: dissemination/paper_accumulation/draft_2026-11-15/pulse_time_notebook_reproduction_2026-11-18/. All10 coefficients match saved notebook output. Prior discrepancy was assistant model/aggregation/alpha-convention substitution; DBM12 bound is not explanation for original population screenshot. Original alpha uses coh+A, native midpoint=-A; display omits baseline. Full covariance SE corrected separately. See reports/2026-11-18-pulse-time-exact-reproduction.md. Original data/figures unchanged.

Per-mouse timing-fit review: dissemination/paper_accumulation/draft_2026-11-15/pulse_timing_individual_review_2026-11-18/individual_fits.png shows all10 early α pairs and DBM12 left-early saved boundary fit. Original timing analysis used per-mouse fits then mean/SEM; population-curve sensitivity is a separate question and does not replace subject-level inference. DBM12 α=-100 is a fit bound outside observed coherence range[-18,+100],105 trials, not a measured threshold. No exclusions/refits; next resolve individual identification.

Timing-average interpretation WITHDRAWN: direction coding correct, but averaging weakly identified time-split coefficients misrepresented the population choice curves. See reports/2026-11-18-pulse-timing-summary-audit.md and dissemination/paper_accumulation/draft_2026-11-15/pulse_timing_summary_audit_2026-11-18/. Data-first curves show directional separation; explicit shared-asymptote population sensitivity has early αleft+4.68/right−10.33, a different estimand. Previous v2 marked with withdrawal notice. No exclusions/forced trends or Figure4 changes.

Primary pulse-time preview now early/middle with all10 mice: dissemination/paper_accumulation/draft_2026-11-15/pulse_psychometric_timing_2026-11-18_v2/early_middle_ten_free4.png. Same6-mouse three-time comparison retained as companion. Absolute α, control-relative β and data SEM unchanged; all10 contributions and summary arithmetic verified. Selection.json/primary_caption.md record adoption for timing review; not yet inserted into Figure4. No refits or commit.

Pulse-time preview: dissemination/paper_accumulation/draft_2026-11-15/pulse_psychometric_timing_2026-11-18_v2/. Author requests absolute midpoint α, no control subtraction; β remains control-relative. Same6 UW mice across3 times;10-mouse earlier-time companion. Fits unstable and assumption-sensitive; no timing claim/tests or Figure4 replacement. Report: reports/2026-11-18-pulse-psychometric-timing.md.

Shared psychometric helper now defaults to deterministic multistart; multistart=False exactly preserves the original solver. Five regression tests pass; all20 saved pulse curves have no worse WLS, with the same2 material improvements. User requested a focused commit of helper/tests/verification. Existing data selections/figures untouched; future preprocessing reruns can change parameter-based selection. Report: reports/2026-11-18-psychometric-helper-multistart.md.

Resumed Figure4 review after Figure3 commit6c0d164. Current artwork: dissemination/paper_accumulation/draft_2026-11-15/figure4_revision_2026-11-18_v5/figure4.png. A and corrected paired B retained; next review C (pulse influence versus response latency), then D/E. Figure3 order remains provisional and committed. No new calculations.

Figure3 working order approved: A conditional accuracy, B model comparison, C model fits, D recovery. Current previews/captions/mapping/verification: dissemination/paper_accumulation/draft_2026-11-15/figure3_story_order_2026-11-18/. Both LL/BIC and bits/BIC comparison alternatives retained; layout provisional. Earlier original-order assembly archived alongside. User requests commit of all Figure3 work; no new fits or push. See reports/2026-11-18-figure3-assembled-preview.md.

Figure3 assembled review previews now at dissemination/paper_accumulation/draft_2026-11-15/figure3_assembled_2026-11-18/figure3_A1.png and figure3_A2.png, with SVG vectors and source hashes. A–D included; A alternative remains open. Report: reports/2026-11-18-figure3-assembled-preview.md.

Candidate Figure3D exponential overlay completed in dissemination/paper_accumulation/draft_2026-11-15/figure3_exponential_2026-11-18/. Original points/SEM retained; equal-mouse trial likelihood, 200 cluster resamples. High-coherence rise/plateau described; 9% tau poorly identified (11/200 bound contacts). No mechanistic tau claim. Report: reports/2026-11-18-control-accuracy-exponential.md. Author approved exponential D; see acceptance.json.

Candidate Figure3D conditional accuracy added at dissemination/paper_accumulation/draft_2026-11-15/figure3_conditional_accuracy_2026-11-18/. Scheduled controls only, equal-mouse means/SEM; original notebook includes 324 scheduled pulses. Separate fixed-fit C/E/ES check shows plateau is not unique to C. Author panel review pending; A–C and Figure4 unchanged. See reports/2026-11-18-control-conditional-accuracy.md.

Current Figure4 artwork: dissemination/paper_accumulation/draft_2026-11-15/figure4_revision_2026-11-18_v5/figure4.pdf. A: left/right pulse-only psychometrics, curves span−100/+100. Corrected paired B adopted by author: α=midpoint, β=coefficient;19-start same-objective individual fits, Holmαp=.01171875 andβp=.13671875. v4 paired result explicitly superseded. Results/caption/Methods and acceptance metadata align; fit-identification caveats retained. Next: review temporal C, then D/E. A and temporal/assignment results unchanged by paired fit audit. See reports/2026-11-18-figure4-paired-update.md and reports/2026-11-18-paired-psychometric-optimization-audit.md. Figure3 checkpoints remain accepted (A alternative choice deferred; B/C approved; cohort recovery text-only). RT diagnostic remains supplementary draft. No new decision-model/pulse simulations, no push.

Selected Figure 1: dissemination/paper_accumulation/draft_2026-11-15/figure1_revision_2026-11-17_v6/figure1.pdf (A–D). C uses control points and author logit_4 fits; D uses left/right-choice mean control RTs, solid traces and shaded pointwise SEM. Exclusions remain in Methods. Figure previews should be images embedded in chat; the initial HTML viewer and packaged Word draft remain older versions, explicitly labeled in README.

Earlier 2026-11-15 checkpoint: accumulated nonignored work saved as12 focused topic commits plus a final handoff commit on mouse-motion-energy; no push. Commit map and checks: reports/2026-11-15-commit-work.md and adjacent JSON records. The writing objective and next step are unchanged.

Figures-first paper packet complete: reports/2026-11-16-figures-first-draft.md. Author requested figures → captions → Methods → Results and comparable decision-making language/structure. Selected files: dissemination/paper_accumulation/draft_2026-11-15/figures_v5/main_figures.pdf and working_draft_v3.docx (same revision in Markdown); separate captions, methods and results files are current. Main figures include completed recovery, sustained pulse influence, individual/cohort uncertainty and matched RT tradeoffs. No new fits or simulations.

Active writing plan: plans/2026-10-26-paper-accumulation-variant.md, next unchecked current step G: Introduction, Discussion, Summary and final title. Working prose follows task → matched accumulation evidence → pulse persistence/dynamics. Original manuscripts and historical results remain intact. Missing author-specific animal/ethics/apparatus/declaration facts stay explicit; human source verification is not fabricated. Exact Neuron formatting remains provisional because the official author page was inaccessible.

The author explicitly retains the Huk-style post-pulse analysis centrally. Foreground sustained directional influence and retain the late decline; compare full trajectories without treating that decline alone as an intrinsic forgetting constant. Completed paired recovery supersedes older incomplete-recovery notes. Several cohort-average pulse predictions are compatible; stronger individual/time-course constraints and PSUIM7 concentration remain visible. The author has waived earlier manually imposed scientific gates.

## Previous focus
Historical notes retained for provenance; use the new direction report and completed-results inventory when these older assessments conflict.

NHP SSM installed and two-mouse pulse-state pilot complete: reports/2026-11-15-nhp-pulse-hmm-pilot.md. Environment /mnt/data/venvs/nhp-glmhmm-2026-11-15 contains the exact author fork; original DDM environment unchanged. Latest user selection: six physical direction × time indicators, congruency views on nonzero coherence. Shared-pulse state model improves future choices in PSUIM6/7; freeing pulse coefficients worsens PSUIM6 and gives unresolved PSUIM7 change. Current-RT validation does not support a consistent state interpretation. No late pulses in these two mice. Final results/figure: dissemination/nhp_pulse_hmm_2026-11-15/RESULTS.md and pulse_hmm_pilot_final.pdf. Next scientific option is a compact joint choice/RT baseline-state account with shared pulse weights, not a larger pulse-weight HMM campaign.

History/state follow-up and bounded positive-gain feasibility completed; report: reports/2026-11-14-history-state-gain.md. Verified original logged row order for all 50 accepted sessions, preserved excluded-row gaps. Continuous bias predicts held-out session portions beyond first-order history; extended history explains much of its benefit in the main pulse mice. Current-RT validation does not identify a common state mechanism. Gain partly improves the RT/late-pulse tradeoff but still underpredicts early pulse amplitude; two-mouse full-training pilot only, not held-out gain validation.

Author clarified task-assigned correct side before latest physical-input selection. Alternate six onset × target-congruency inputs remain coded/exported/tested in dissemination/nhp_ssm_2026-11-15/target_inputs_v2/. Exact SSM source is vaibrainium/ssm at a109af369797d852904fd9496f3532524de8f15a; installation and actual fork-based fits are now complete as above. UCLA target is reconstructed from Response/Correct; provenance limitation remains in reports/2026-11-15-nhp-ssm-target-congruency.md.

Literature assessment: dissemination/attention_decision_review_2026-11-14/ (32 verified/curated reference records). Response-delay pilot remains complete and unhelpful; see reports/2026-11-14-response-delay-pilot.md. Historical protocols below predate the author's current exploratory authorization.

Mapping x accumulator + nominal-coherence fits complete (1,260; exploratory, no rules): power/norm mappings fit slightly better
than linear, integrators beat E/ES under every mapping, no family reproduces the pulse effect per mouse; all integrators
predict a late reversal (reports/2026-11-09-mapping-accumulator-exploratory.md). Next: rules discussion with the author.
Fits now checkpoint every DE generation and resume after preemption (plans/2026-11-08-fit-checkpointing.md; ckpt-all requeues at ~8 h).
Joint control + pulse refits done (reports/2026-10-29-joint-control-pulse-refits.md): fitting pulses does not make any family reproduce the pulse effect; next decision: race-model illustration (author).
Leak vs urgency from pulse trials (author question 2026-10-28): research done, plan done. Verdict: existing descriptive
signatures cannot separate them; the pulses are informative in principle (S1 profile separates leak >= 1 /s from the
leak-free model by 2-10 SE in PSUIM6/7) but no family member reproduces the observed sustained 0.3-1.2 s effect without a
late reversal, so a joint (L, u, w) fit would fail falsification before deciding L vs u. Route with stop rules proposed;
author to fix thresholds (reports/2026-10-29-pulse-leak-vs-urgency.md; literature:
dissemination/reports/pulse-leak-vs-urgency-literature-2026-10-29.md).
S6 panel review complete: roadmap `dissemination/paper/np/panel/roadmap.md` (simulated major revision, 7 P0/14 P1/3 P2). Waiting at G5 for author disposition (`np/checkpoints/G5.md`).
Manuscript-facing text converted to American spelling (D010; spine re-locked; `scripts/paper/americanize_spelling.py`); Fig 2 v6 / Fig 3 v5 re-exported with US labels (data identical). Plan done.
G4 is approved and the exact N105–N107 Methods patch is applied. The manuscript has been assembled, independently
coherence-reviewed and repaired without scientific-scope changes. Supplementary Figure S6 v2 is selected with adjacent
source tables and audited denominator record N108. Integrity audit 1 passed after a bounded-fix recheck.
The exploratory pulse follow-up status is unchanged: the tau_p pilot failed its frozen criteria and modelling stopped;
its independent check remains pending before any formal manuscript claim.

Older draft dissemination/paper/manuscript_2026-10-22.md includes first-pass gate failures and predates adoption of amendment 6. Newer draft: manuscript_2026-10-23.md. Timing tests remain withheld after both revised gates failed.
Primary paper question: integration versus extrema detection; primacy secondary, conditional on adequacy/sensitivity.

## Active plans
- plans/2026-12-22-figure5-six-model-recovery.md : setup and 120 fixed pairs complete; next step is commit/push, Hyak sync, and the 12-fit smoke
- plans/2026-12-22-fast-error-reviewer2.md : observed analysis and local smoke tests done; next submit archived-winner simulations and 120 matched Z0/Z1 fits on Hyak, sync, summarize, and report
- plans/2026-11-28-figure-by-figure-review.md : continue the notebook-native figure review; current user changes are in progress and were left untouched
- plans/2026-11-28-figure-by-figure-review.md : sequential review on clean branch; next step Figure 1 panel-by-panel alignment
- plans/2026-11-19-choice-misfit-followup.md : choice misfit follow-up; PW and pulse-weight fits scored 2026-11-20 (neither fixes the PSUIM6/7 residual); next: author OK on rig check, then 4i
- plans/2026-10-29-control-paper.md : third paper (control trials only, Stine 2020 framing) in dissemination/paper_control/; G1 approved 2026-10-30 (D004), spine locked, stage S2; paired recovery 42579825 analysed: E separated (provisional, ES fits not yet submitted)
- plans/2026-10-28-full-recovery-matrix.md : ON HOLD (author); recovery rerun on fixed CPU datasets if it becomes necessary
- plans/2026-10-26-v2-refits-and-strategy-recovery.md : responded-only refits + full point-3 re-run (amendment 9); commands ready; next: user syncs code, submits R1-R6 (460), then F1a (80) and P1-P4 (850)
- plans/2026-10-26-paper-accumulation-variant.md : resumed under current author authorization; figures/captions/Methods/Results packet complete in draft_2026-11-15/; next current step G is Introduction/Discussion/Summary/title. Historical gated stages superseded.
- plans/2026-10-23-pulse-followup-parallel.md : A-E, G1, F3 pilot done (FAIL -> modelling stopped); next: H2 check of pilot, H4 finalize; original primacy procedure remains closed
- plans/2026-10-23-amendment-4-extrema.md : code done and checked; next: Hyak fits (commands in analysis log 8.4d)
- plans/2026-10-22-primacy-analysis-code.md : done; next: predictive check (gate 1) first pass when 8.4c batch 1 lands
- plans/2026-10-20-paper-writeup.md : Methods/Results/legends passed; next: mandatory author midpoint verification, then Discussion drafting
- ../dissemination/reports/mouse-ddm-next-steps.md : analysis plan (kept in dissemination/reports); steps 0–3 done
  (3.3 confirmed the strict model); next: guess-bias fits, fit quality, gate 1 first pass, recovery (jobs running)

## Recent reports (newest first, keep about 10)
- reports/2026-12-27-comment6-reduced-cv-results.md — audited full reduced-coherence Figure 5 comparison and reviewer reply
- reports/2026-12-25-comment7-rt-floor.md — fixed-fit response-floor audit and prediction check
- reports/2026-12-25-comment6-full-coherence.md — fast-guess attribution, initial reduced fixed-fit scoring and Hyak setup
- reports/2026-12-25-comment5-predictive-check.md — matched leaky and zero-leak predictions for Figure 4D and 4E
- reports/2026-12-25-figure5-six-model-recovery-results.md — primary results, confusion gaps, and parameter recovery
- reports/2026-12-22-figure5-six-model-recovery-setup.md : audited 60 source fits/25,493 trials and generated 120 fixed checksummed pairs; 720-fit Hyak workflow awaits authorization
- reports/2026-12-22-power-pulse-weight-results.md : neither pulse-weight extension improves held-out prediction; small OOF bias-gap reduction leaves ~5.9 pp mismatch
- reports/2026-12-22-power-pulse-weight-setup.md : 180-fit power-winner pulse-weight workflow audited and ready; no scientific results until Hyak completes
- reports/2026-12-22-fast-error-observed-setup.md : observed fast-error means are negative at all four coherences but primary 9/18/36 contrasts do not survive Holm; production Figure 5 simulations and matched Z refits await Hyak
- reports/2026-12-22-no-pulse-leak-results.md : free leak gains 0.00520 bits/trial, BCa CI excludes zero, but effects are heterogeneous and four full-data lambdas are effectively zero
- reports/2026-12-21-figure1-control-population.md : Figure 1C–D regenerated from exact 14,014 archived DDM control IDs; one missing-duration descriptive control excluded and prior correct/incorrect revisions traced
- reports/2026-12-21-no-pulse-leak-setup.md : exact Figure 3 population and matched fit workflow verified; Figure 5 taus extracted; production fits await author-run Hyak launch
- reports/2026-12-13-figure6-model-data-uncertainty.md : selected all-trial model underpredicts pulse-choice separation by 6.30 points; mouse-level RT discrepancy intervals include zero
- reports/2026-12-13-joint-ranking-uncertainty.md : top joint model has a small, uncertain equal-mouse advantage; paired CI includes zero and fixed-fit rescoring wins 4/5 seeds
- reports/2026-12-12-all-trial-nominal-pulse-weight-setup.md : shared and onset-specific nominal pulse weights exactly nest the selected all-trial model; 120 author-run Hyak tasks prepared
- reports/2026-12-12-nominal-nonlinear-domain-results.md : Eight nominal nonlinear leak/urgency families audited and scored; current Figure 5 winners retained, temporal mismatch persists.
- reports/2026-12-12-nominal-nonlinear-domain-fit-setup.md : six-batch, 360-task extension adds all-trial no-sv and pulse-only power/norm candidates with/without sv under a separate autosubmit state
- reports/2026-12-11-nominal-nonlinear-lu-fit-setup.md : two missing nonlinear nominal-coherence leak-plus-urgency candidates are validated and ready as 120 author-run Hyak tasks
- reports/2026-12-11-urgency-ugm-naming.md : UGM is a constrained short-memory leak-plus-urgency candidate, not a separate decision rule; Figure 5 and Methods terminology queued for coordinated revision
- reports/2026-12-08-figure-captions-methods-draft.md : six current figure captions and a complete Methods draft, with analysis scope reconciled and missing author details retained as placeholders
- reports/2026-12-08-figure6-legend-completion.md : Figure 6 legend restored clipped entries and added the previously unexplained observed-RT and SEM encodings.
- reports/2026-12-06-selected-figures-pdf-layout.md : six unique PDF-selected pages redraw from individual subplot code; 20 panels plus the Figure 6 legend are collected as independently editable SVGs
- reports/2026-12-04-figure5-family-alternatives.md : Figure 5 alternatives separate a 19-model fitted-sv core from 23 grouped non-core candidates and add a family-level winner comparison
- reports/2026-12-01-notebook-native-figure5.md : Figure 5 now builds four standalone panels and both 5A/5B composites directly in the notebook from canonical score tables; no completed artwork or crop operations remain.
- reports/2026-11-30-notebook-native-figures-3-4.md : Figures 3–4 now render/export standalone notebook-native panels before their composites; Figures 5–7 remain pending.
- reports/2026-11-30-model-nomenclature.md : active figures/manuscript use canonical ACC/RF/ED × ME/Coh labels while immutable analysis IDs remain reproducible
- reports/2026-11-28-individual-panel-exports.md : All seven figure notebooks now provide 28 independent, revisioned PNG/SVG panel exports; 24 live panels render directly at 600 dpi.
- reports/2026-11-28-all-figure-notebooks.md : Seven editable figure notebooks execute successfully; variants remain within Figures 5–7 and exports are non-overwriting.
- reports/2026-11-28-direct-data-figure-notebook.md : Figure 1 notebook now recomputes from canonical trials; accepted summaries match and stale-CSV/OpenCV dependency issues are removed
- reports/2026-11-28-figure-review-framework.md : fixed standards for figure review, model-domain labels, direct predictions, support, and pulse-claim scope
- reports/2026-11-28-transient-channel-results.md : transient high-pass channel fails A/A2; no reliable held-out or early-pulse-residual improvement, baseline retained
- reports/2026-11-27-choice-rt-pareto-results.md : weighted likelihood does not rescue pulse timing; choice-only fails RT/nonresponse adequacy
- reports/2026-11-26-choice-rt-pareto-preparation.md : Prepared 240 checkpointed choice-weight refits and common-scale held-out scorer; no jobs submitted or results interpreted.
- reports/2026-11-25-figure7-simulated-pulse-checks.md : Fixed-parameter 7A/7B checks; pulse-only winner is closer on choice shift, onset primacy and persistence, but still underpredicts pulse magnitude and timing dependence.
- reports/2026-11-25-direct-model-points-eight-figure-review.md : Removed logistic smoothing from model overlays and assembled/validated the eight current PNG previews.
- reports/2026-11-25-best-pulse-only-model-fit-preview.md : Pulse-only bits winner overlaid on pulse data with an explicitly out-of-domain control prediction; no new fits.
- reports/2026-11-25-best-all-trial-model-fit-preview.md : Full-fit all-trial winner overlaid on matched control/pulse choice and RT summaries; preview only, no new fits.
- reports/2026-11-25-figure5-bits-ranking.md : Figure 5 alternative ranks all 22 pulse-only models by equal-mouse held-out joint bits/trial; winner unchanged
- reports/2026-11-25-informed-guess-criteria.md : informed fast guesses fail A/A2; PSUIM6/7 w>0.05 in 5/5 folds and ΔNLL about -10 each, control excess 283->204, but early-pulse residual shrinks only to 0.76-0.82x; norm UGM no sv stays
- reports/2026-11-24-informed-guess-profile.md : informed guesses w≈0.5, lag 0.1 improve PSUIM6/7 held-out NLL ~8-9 at fixed params, DBM12 worse; w recoverable, read_lag not
- reports/2026-11-24-lit-followups-results.md : Fig 4D tau=1.11 s does not identify leak (zero-leak model ~0.8 s; leak 0-2 /s all compatible); front-end onset gain 1.05-1.57x, not the PSUIM6/7 gap; evidence-reading fast guesses (0.1 s lag) take PSUIM7 early pulse 11.4->21.3 pp (data 25.1), overshoot evidence-blind mice; candidate fit family pending approval
- reports/2026-11-24-lit-brunton-piet-molano.md : Brunton/Piet/Molano reviewed vs story; spine Brunton citation overstated (no snapshot/extrema test); proposes Figure 4D exponential calibration and front-end gain account of 4C; no analyses run
- reports/2026-11-24-current-figure-compilation.md : two verified six-page review PDFs retain both Figure 3 alternatives and label Figures 5/6 provisional
- reports/2026-11-20-pulse-weight-joint-criteria.md : joint pulse weight fails A/A2 (w stays 1 in PSUIM6/7); session check clean; PSUIM6/7 closed as stable mouse-specific deviation pending rig-check OK
- reports/2026-11-20-pw-fits-criteria-a.md : gain decay / signed leak fail strict (A) and exploratory (A2) criteria in all 4 pairs; primacy ruled out for PSUIM6/7 residual; PSUIM7 no-sv alone -94 NLL with gain_decay 2.9 but control excess doubles
- reports/2026-11-19-pulse-onset-error-hazard.md : 100%-coh incongruent pulses do not trigger clustered errors at 150-400 ms (ratio 1.15 [0.76,1.54]); excess later (other 8 mice 1.50 [1.09,1.92])
- reports/2026-11-19-top4-multiseed-pulse-effect.md : norm UGM no sv best at 5/5 seeds but lead mostly PSUIM6/7; early-pulse residual mostly PSUIM6/7; data pulse effect does not shrink with coherence
- reports/2026-11-19-choice-excess-cell-type-sv.md : choice excess not pulse-specific (controls too, PSUIM6/7); held-out excess in early/low-coh pulse cells, not 100% or late; guess_lapse not queued; sv 5-35x ME drift spread
- reports/2026-11-19-choice-g2-all-families.md : choice excess driven by sv (all no-sv < all sv), not front end; power fixes slope but not excess; persists without PSUIM7
- reports/2026-11-19-choice-rt-weighting.md : no choice/RT weighting bug; held-out pulse choice misfit real but small (excess G² 287–489 over 11,479 trials), systematic slope, PSUIM7-heavy
- reports/2026-11-19-pulse-onset-diagnosis.md — Direct choice residuals, mouse weighting, within-session recurrence and primary literature on pulse encoding and commitment.
- reports/2026-11-18-pulse-model-primacy.md : normalized UGM/no sv closest pooled primacy readout but too shallow; matched6 sensitivity changes ranking.
- reports/2026-11-18-figure4-finalization.md : latest v13 finalized; tests/reproduction pass; changes committed in scoped chunks.
- reports/2026-11-18-pulse-exponential-preview.md : standalone descriptive exponential; saved mouse-bootstrap uncertainty, Figure4 unchanged.
- reports/2026-11-18-figure4-persistence-sequence.md : restored persistence D, dilution E; A–C preserved; assignment supplementary.
- reports/2026-11-19-pulse-pdf-adoption.md : reuse persistence curve and dilution companion; keep detailed support supplementary.
- reports/2026-11-19-figure4C-ordinal-timing.md : ordinal timing inserted as C; other panels preserved, interaction backup.
- reports/2026-11-18-pulse-time-ordinal.md :1/2/3 coding; all-available slope supported, matched6 inconclusive, two-stage comparison p.0532.
- reports/2026-11-18-pulse-time-continuous.md : actual-time slope negative, cluster borderline/jackknife inconclusive; primary exploratory test.
- reports/2026-11-18-cluster-frequency-correction.md : trial-count finite correction restores aggregation invariance; version2 covariance outputs current.
- reports/2026-11-18-pulse-time-mouse-fixed-effects.md : joint mouse-offset regression supports conditional directional alpha; final clustered inference/sensitivities saved.
- reports/2026-11-18-pulse-timing-trial-accounting.md : exact3,783 exclusions;0 retained label changes; sensitivity bundles multiple selection rules.
- reports/2026-11-18-pulse-time-per-mouse-joint.md : correct per-mouse joint model supports original-mask α pattern, eligibility sensitivity unresolved.
- reports/2026-11-18-pulse-time-exact-reproduction.md : exact original joint model reproduced; assistant specification mismatch resolved.
- reports/2026-11-18-pulse-timing-summary-audit.md : withdraw misleading mean-of-individual timing coefficients as population summary; data-first and shared-asymptote sensitivity.
- reports/2026-11-18-pulse-psychometric-timing.md : timing parameter previews and notebook audit; absolute α clarified.
- reports/2026-11-18-psychometric-helper-multistart.md : shared multistart default, exact legacy opt-out and regression checks.
- reports/2026-11-18-control-accuracy-exponential.md : descriptive saturation overlays; weak-coherence tau instability.
- reports/2026-11-18-control-conditional-accuracy.md : new candidate Figure3D, selection audit and fixed-fit specificity check.
- reports/2026-11-18-figure4-paired-update.md : author adopts corrected paired B; Results/acceptance metadata aligned, current Figure4 v5.
- reports/2026-11-18-paired-psychometric-optimization-audit.md : corrected suboptimal individual fits; same-design Holmαp=.0117, βp=.1367; v5 supersedes paired v4.
- reports/2026-11-18-figure4-paired-psychometrics.md : paired α/β B added; fit instability retained, corrected exploratory tests, A and original time-course values unchanged.
- reports/2026-11-18-figure4A-pulse-psychometrics.md : A pulse-only points/SEM and author four-parameter fits, B–D unchanged.
- reports/2026-11-18-figure4-review.md : next pulse-influence figure A–D re-exported unchanged; begin panel A review.
- reports/2026-11-18-figure3-commits.md : four focused Figure3 checkpoints plus final handoff; no push.
- reports/2026-11-18-figure3C-accepted.md : C approved, standalone source-verified artwork saved; A–C panel review complete, A alternative choice deferred.
- reports/2026-11-18-cohort-recovery-text-only.md : D result moved to Results text; current Figure3 A–C, historical artwork excluded.
- reports/2026-11-18-figure3D-intuitive.md : direct-label group-recovery D redesign; same exact rates/counts, conditional interpretation retained.
- reports/2026-11-18-figure3B-accepted.md : B approved; accepted smooth C-only psychometric/chronometric artwork preserved; next recovery C.
- reports/2026-11-18-control-C-optimization-pilot.md :270 profiles/9 local restarts; independent100-rep checks show no reliable joint improvement, conditional CV not expanded; current fits retained.
- reports/2026-11-18-control-psychometric-slope.md : raw C predictions understate intermediate-coherence sensitivity; assess optimization/gain-variability-guess tradeoff before nonlinear mapping; no new fits.
- reports/2026-11-18-control-rt-supplement.md : RT diagnostic retained as supplementary draft with further revision pending; number unassigned.
- reports/2026-11-18-control-rt-score-diagnostic.md : all150 held-out C/E/ES scores reproduced; C gains middle RT bins, alternatives slowest bins; absolute quantile diagnostic complete.
- reports/2026-11-18-figure3B-mean-versus-score.md : E/ES closer to group mean RT by descriptive RMSE; C retains better archived held-out quantile score; distinct estimands/fit sources.
- reports/2026-11-18-figure3B-model-c.md : C-only psychometric/chronometric panel B from full-control fits; held-out scores remain prediction assessment; pulse deferred.
- reports/2026-11-17-ddm-likelihood-audit.md : Figure 3 DDM objective and sampled scores reproduced. Fold-specific RT quantiles and sparse choice cells qualify held-out score interpretation.
- reports/2026-11-18-figure3B-control-fits.md : B replaced by control psychometric/choice-conditioned RT data/model overlays; full-control predictions verified; one-trial Fig1 difference documented.
- reports/2026-11-18-figure3-remaining-panels.md : reviewed B decomposition and C/D recovery; start B, D supplementary placement proposed.
- reports/2026-11-17-figure3A-final-alternatives.md : both dual-axis alternatives author-finalized and added to paper packet; final A selection deferred.
- reports/2026-11-17-figure3A-metric-alternatives.md : two panel-A alternatives, dual-axis NLL/BIC and separate bits/BIC subpanels; verified rendering only.
- reports/2026-11-17-figure3-absolute-bic.md : absolute BIC preview; same source scores, mean differences checked against prior ΔBIC.
- reports/2026-11-17-figure3-bits-bic.md : verified joint test bits, choice-only bias-normalized bits and independently rescored QMLE ΔBIC; B/C previews ready.
- reports/2026-11-17-figure3-review.md : model figure committed; control-results redesign begins with prediction-source audit.
- reports/2026-11-17-figure2-review.md : Figure 1 checkpointed; initial Figure 2 panel walkthrough and model-introduction recommendation.
- reports/2026-11-17-basso-rt-display.md : verified Basso RT plotting precedents; mean-vs-median distinction and D recommendation.
- reports/2026-11-17-figure1-review.md : Figure 1 initial walkthrough; author discussion pending.
- reports/2026-11-15-commit-work.md : accumulated analysis/code/results/drafts split into topic commits; intended-environment tests pass; no push.
- reports/2026-11-16-figures-first-draft.md : four figures, captions, Methods and Results assembled with source records and an editable packet; comparable-paper structure applied; next is remaining manuscript sections.
- reports/2026-11-15-huk-pulse-interpretation.md : author retains main-paper pulse analysis; original Huk/Shadlen explicitly separates persistence evidence from estimating leak; no results changed.
- reports/2026-11-15-paper-direction.md : recommends original accumulation-first paper with pulse constraints central; completed recovery retained, attention/state headline unsupported; Neuron mechanism advance remains unresolved.
- reports/2026-11-15-nhp-pulse-hmm-pilot.md : installed exact fork; 132 converged fits; baseline/history states predict future choices, state-specific pulse weights do not help consistently; original environment preserved.
- reports/2026-11-15-nhp-ssm-target-congruency.md : exact author's SSM fork/revision pinned from NHP lock; target-relative six-category export audited including zero coherence; isolated setup prepared, no installation/fits.
- reports/2026-11-14-history-state-gain.md : chronology verified against original logs; persistent choice bias predicts future session portions; gain partly improves RT/late pulse but early effect remains too small; NHP six-type adapter ready, congruency definition pending.
- reports/2026-11-14-attention-decision-literature.md : literature revises next priority to history/state diagnostics, then gain feasibility; attention/encoding alternatives and scoring limitations mapped to existing data.
- reports/2026-11-14-response-delay-pilot.md : variable postdecision delay fails to resolve RT/pulse mismatch in PSUIM6/7; new implementation/tests, original folds, 90 audited held-out scores; gain variability proposed next.
- reports/2026-11-13-pulse-weight-signatures.md : free pulse weights (shared / per time) raise PSUIM6/7 early effect only to 6.5-7.5 pp (data 15.5 / 13.5); best early chi2 74.6, worse than normalized UGM no sv; BIC +274 to +907

## Known issues
- Fast-error production model results are not yet available. Observed primary equal-mouse differences are negative at 9/18/36/100%, but Holm-corrected sign-flip tests at 9/18/36% are not significant in the primary all-mouse analysis; the >=10-per-outcome/direction sensitivity retains fewer mice and is significant only at 36%. Treat this as an interim observed-data result until production simulations/refits complete. Source: `dissemination/fast_error_2026-12-22/v001/observed_*`.
- The matched no-pulse leak result is interval-method sensitive at N=10: the prespecified mouse-level BCa CI excludes zero, but the conventional paired-*t* CI includes zero. Four full fits and 11/50 CV fits place λ near zero. Report the small effect and weak per-mouse identification rather than claiming decisive leak detection. See reports/2026-12-22-no-pulse-leak-results.md.
- Figure 6's selected all-trial model underpredicts the directional pulse-choice contrast even though its aggregate RT discrepancies are centered near zero. Treat this as a substantive model constraint, not overall model-data agreement. The intervals condition on fixed seed-0 full-fit predictions and omit parameter/Monte Carlo uncertainty. See reports/2026-12-13-figure6-model-data-uncertainty.md.
- The top two all-trial Figure 5 models are weakly separated: `power_leak_urgency - power_ugm` = +0.000725 bits/trial with paired 95% BCa CI [-0.005755, +0.004937], and one of five fixed-parameter simulation seeds reverses the ranking. Do not describe the leader as uniquely supported. See reports/2026-12-13-joint-ranking-uncertainty.md.
- Figure 3 remains an assembly notebook: its four individual panel cells copy native vector SVG and 240–300 dpi PNG artifacts without resampling. Prefer SVG for publication or rebuild panels directly during Figure 3 review. See reports/2026-11-28-individual-panel-exports.md.
- The remaining early low-coherence pulse mismatch is not rescued by pulse weighting, primacy/leak variants, informed guesses, choice-likelihood reweighting, or the transient high-pass channel. Treat it as a model limitation/constraint rather than evidence for an identified missing mechanism. See reports/2026-11-28-transient-channel-results.md.
- Choice–RT Pareto sweep is complete. Weighted objectives/BIC remain incomparable; common weight-1 rescoring shows no moderate-weight rescue. Choice-only conditional-RT terms can be zero in sparse cells, but fixed simulations independently show catastrophic RT/nonresponse failure. See reports/2026-11-27-choice-rt-pareto-results.md.
- Figure 7 panel A uses matched fit-browser summaries and is not the exact final Figure 4A trial table; B/C use the exact Figure 4C/4D estimators. Keep panel-specific populations explicit. Two-seed model bands are simulation stability only.
- 2026-11-19: container GPU lost mid-session (NVML init fails, torch.cuda False); simulations fall back to CPU Numba (<=0.17 NLL per fold vs CUDA archives). Restore before CUDA-matched rescoring.
- Figure4 paired psychometrics: v4 parameter fits/p values superseded by v5 after multistart optimization audit. Use v5 for current inference; parameter identifiability remains limited.
- Control-C optimization pilot: original */control/independent_evaluation.json files are INVALID due to baseline-label collision. Use validation_v2/ and confirmation_100reps/ only; maps/optimizer traces unaffected. See pilot README/report.
- Figure 3 held-out quantile score estimates RT cuts on each test fold and gives sparse condition-by-choice cells a choice-only contribution (1,990 of 14,014 controls). Report it as an outcome-binned score. See reports/2026-11-17-ddm-likelihood-audit.md.
- 2026-11-16 draft: animal/ethics/task author facts and final declarations are missing; named-human source verification pending. Neuron author-page access failed, so exact formatting is unverified. Office pagination not rendered locally; native-size figures and DOCX structure/math were checked.
- Pulse-HMM setup complete in its isolated environment; use that interpreter for ssm. Pilot is choice-only and has no late pulse observations in PSUIM6/7. Alternate UCLA target-congruency inputs use reconstructed targets, not independent target logs. See 2026-11-15 SSM/pilot reports.
- Serial results condition on selected sessions/responded choices. Original logged row order verified; masking excluded records does not model informative missingness. Latent timescales are saved-record steps, not elapsed time or known distinct presentations.
- Response-delay pilot is bounded and exploratory, with no recovery/parameter intervals or group inference. PSUIM6 small NLL rankings remain seed-sensitive; PSUIM7 large RT advantage of drift variability persists. Pulse predictions use out-of-fold parameters and differ from earlier full-fit signatures (response-delay report).
- Fitted NLL (train_nll) is evaluated at the fit's own noise draw (optimistic, model-dependent): use rescored_nll_2026-11-12.csv / model_ic_*_2026-11-12_rescored.csv, not model_ic_*_2026-11-11.csv (reports/2026-11-12-rescored-ic.md).
- 2026-11-12 (resolved same day): /mnt/data was empty because the container started while the NAS was unmounted and a plain bind mount does not pick up later host mounts. docker-compose.yaml now binds host /mnt to /mnt/host (rslave) and links /mnt/data -> /mnt/host/cnc_backup/vaib_data/mouse-pulse-experiment at startup; NAS remounts now appear without a restart. If the NAS drops, /mnt/data reads as an empty local dir and writes go to local disk: check `findmnt -R /mnt/host` before long jobs. Claude history persisted to host ~/.claude-docker (CLAUDE_CONFIG_DIR=/root/.claude).
- Choices vs RTs (choice_binomial_nll_2026-11-12.csv, scripts/ddm/choice_fit_binomial.py): on pulse trials, no-sv fits predict choices better than their sv counterparts (pulse-only: NLL -26 to -60, 8-9/10 mice; all-trial pairs too); sv wins the combined likelihood through RTs.
- Choices after 5 s (13.7% of trials) are stimulus-driven (accuracy equal to on-time); "no response" is a misnomer. RT floor 0.3 s. Choice-history effects not in any model (reports/2026-10-29-behavior-exploration.md).
- 2026-10-29: all-trial (control + pulse) responded-only fits differ from control-only fits in the 4 UCLA mice (median ratio a 0.82, drift_gain 0.85, sv 0.76, ndt 1.9) but not in UW (about 1.0). The parameter table parameters_common_model_resp_2026-10-27.md uses the all-trial fits. UPDATE 2026-10-29: not reproduced by the joint no-freeze refits (primary ratios ~1.0; equal-NLL fits with different parameters = ridge; reports/2026-10-29-joint-control-pulse-refits.md). Cause not identified: UCLA pulse ME understated only 1.13-1.20x (reports/2026-10-29-ucla-pulse-me-nofreeze.md; refit deferred) or pulse misfit pressure; rig and mouse are confounded. Until resolved, compare mice on control-split fits or show both.
- 2026-10-29: paired-recovery fix implemented (4dbef52); rerun 42579825 done and valid (reports/2026-10-30-paired-recovery-cohorts.md); ES cells (180) not yet submitted.
- 2026-10-28: all strategy recoveries (F1a, ES, ESx/DDMx, cross matrix) are unpaired: synthetic data differ between candidates (63/80 datasets). F1a k = 5 / THESIS_B provisional (reports/2026-10-28-recovery-synthetic-data-mismatch.md). Old 500-fit variant recovery also suspect (GPU synthesis; not checkable). Fix + rerun pinned by author; do not cite recovery results meanwhile.
- 2026-10-27 author rule: trials without a response by 5 s (435 no RT + 4,102 RT > 5 s = 4,537) must not enter any analysis. All existing DDM fits, gates, calibration, pulse-gain diagnostics and the primary pulse contrast (1,709 unresponded) included them; superseded for the accumulation-first paper by responded-only refits (--responded_only). The first paper version is not yet redone.
- DDM inputs label 48 UCLA no-response pulse trials as controls (direction lost in notebook 0.0); the 15 trials dropped for invalid duration are responses during the pulse (outcome-dependent). Existing inputs unchanged (pulse-data report).
- UW: one |coherence| per session (18% or 36%) schedules only rightward pulses; excluded from signed and pulse-vs-control contrasts (pulse-data report).
- Both replays redraw noise directions at pulse offset; removing the mean pulse component is not a physical no-pulse
  replay. The paired physical-omission audit found identical pre-onset streams, post-offset random-stream divergence and
  no resolved late sign-aligned mean at the audited sample size (pulse-stimulus report; Figure 2D).
- Primacy: original and revised gates FAIL; timing test not run; calibration shows ~no power at 10-40% decay. Final
  under amendment 6 item 8 (analysis log 5.11; reports/2026-10-23-amendment-6-result.md).
- Historical first-pass gates failed (departure +0.30 logit vs predicted effect 0.03), using preliminary control fits and one divergence each; superseded by the completed amendment 6 gate review for current status.
- Pulse-specific strategy test has low sensitivity under frozen fitted candidates (1/20 extrema, 0/20 integrator correct); predicted effects differ by ~0.01 logit. Do not infer equivalence or independent pulse confirmation from an inconclusive result.
- Recovery: sv false-positive rate 7/20 at working threshold; guess-delay parameter poorly recovered. sv bounds and high-coherence error/late-response misfit limit mechanism interpretation (arriving-results report).
- Hidden-coherence k = 0.50 is a shared-model estimate; paired across-mouse coefficient comparison p = 0.492. Notebook controls use RT-dependent labels; scheduled-control sensitivity remains pending (first-draft report).
- Manuscript contains explicit pending/missing sections and unverified author-source records; selected main artwork is
  indexed separately in `dissemination/paper/figures/figure_build_2026-10-26.md`.
- Primacy test: predicted pulse effect ~0.025 logit; test likely cannot detect primacy (analysis log 5.7).
- Psychometric lapses (9–53%) are not captured by the fitted lapse; high-coherence errors probably absorbed by sv.
- Screen geometry not corrected in ME (ME methods §3.7).

## Decisions
- 2026-12-22: Describe the no-pulse comparison as a modest equal-mouse predictive advantage for free leak, qualified by interval-method sensitivity and weak/near-zero per-mouse leak identification; do not claim that control trials cleanly distinguish a finite leak mechanism. See reports/2026-12-22-no-pulse-leak-results.md.
- 2026-12-21: Use the exact 14,014 original DDM control IDs for Figure 1C–D and report the broader 14,015-table count only as provenance for the one missing-duration exclusion. See reports/2026-12-21-figure1-control-population.md.
- 2026-12-13: Describe Figure 6 as capturing broad RT structure while underpredicting the directional pulse-choice effect; report the mouse-level discrepancy interval and retain Figure 6 as a descriptive full-fit check. See reports/2026-12-13-figure6-model-data-uncertainty.md.
- 2026-12-13: Keep `power_leak_urgency` as the all-trial point-score leader, but explicitly state that it is not reliably separated from `power_ugm`; the paired mouse-level CI includes zero and multiseed scoring retains the ranking in 4/5 seeds. See reports/2026-12-13-joint-ranking-uncertainty.md.
- 2026-12-12: Restrict the nominal pulse-weight test to all-trial normalized nominal coherence + ordinary leak/urgency without `s_v`; fit one shared and one onset-specific extension, with no pulse-only or broader factorial expansion. See reports/2026-12-12-all-trial-nominal-pulse-weight-setup.md.
- 2026-12-12: Retain the existing all-trial `power_leak_urgency` and pulse-only `pulse_norm_ugm_no_sv` Figure 5 winners. Treat the new normalized-nominal no-`s_v` pulse model as a near-tied supplementary candidate; do not launch shared pulse weighting because it cannot provide the missing temporal dependence. See reports/2026-12-12-nominal-nonlinear-domain-results.md.
- 2026-12-11: Do not present urgency and UGM as fundamentally different decision mechanisms. Use accumulator-with-urgency, leaky-accumulator-with-urgency, and short-memory leaky accumulator with urgency (UGM variant); distinguish fitted candidates by their constraints and normalization. See reports/2026-12-11-urgency-ugm-naming.md.
- 2026-11-30: Use ACC-ME, RF-ME, ED-ME, ACC-Coh and ED-Coh in all active presentation surfaces; retain C/E/ES/DDMx/ESx only as internal analysis IDs and in historical provenance. See reports/2026-11-30-model-nomenclature.md.
- 2026-11-28: Use independent revision-tagged panel cells as the manual figure-editing workflow; live panels export directly at 600 dpi and editable-text SVG, with no implicit overwrite. See reports/2026-11-28-individual-panel-exports.md.
- 2026-11-28: Review figures against the corrected accumulation/pulse framework; do not revert to the older unqualified “confirmed primacy/leaky+urgency winner” summary. See reports/2026-11-28-figure-review-framework.md.
- 2026-11-28: Retain `pulse_norm_ugm_no_sv`; the transient high-pass family fails A/A2 and does not replace the Figure 6/7 pulse-only winner. See reports/2026-11-28-transient-channel-results.md.
- 2026-11-27: Retain the weight-1 normalized UGM/no-sv pulse model; weighted refits are supplementary/internal diagnostics, not replacement models. See reports/2026-11-27-choice-rt-pareto-results.md.
- 2026-11-15 (client date): Author explicitly requested local commits of all accumulated work in digestible chunks. Checkpointed without pushing; reports/2026-11-15-commit-work.md.
- 2026-11-16: Follow author-selected figures → captions → Methods → Results order; apply comparable decision-making paper structure in original prose. First packet complete; Introduction/Discussion/Summary next. reports/2026-11-16-figures-first-draft.md.
- 2026-11-15: Author preference: retain Huk-style persistence/decline analysis centrally. Primary-source check supports sustained integration interpretation and cautions against a direct intrinsic forgetting estimate; reports/2026-11-15-huk-pulse-interpretation.md.
- 2026-11-15: Publication-direction recommendation (author adoption pending): retain accumulation-first argument and make pulse predictions the central mechanistic constraint; see reports/2026-11-15-paper-direction.md. No new manual gates or fitting campaign.
- 2026-11-15: latest asynchronous selection sets physical direction × time inputs as primary, nonzero-coherence congruency views. Installed pinned SSM with user authorization; completed bounded two-mouse pilot. Retain shared pulse weights as the simpler benchmark; no consistent predictive benefit for state-specific pulse coefficients (NHP pulse-HMM pilot report).
- 2026-11-15: author defines congruency relative to task-assigned correct side. Implemented six onset × congruency categories with target sign for right/left modeling; keep zero-coherence pulses and original masks. Use SSM fork pinned by the NHP lock, in a separate environment when installation is authorized (NHP SSM/target-congruency report).
- 2026-11-14: positive gain feasibility tested with common-parameter refits in PSUIM6/7; improves part of RT/late-pulse tradeoff, still misses early pulse amplitude. Do not label attention or treat training scores as held-out validation. NHP source reuse audited; physical six-type inputs prepared pending congruency clarification (history/state/gain report).
- 2026-11-14: literature recommendation is history/state diagnostics before another fit campaign; distinguish positive sensitivity gain from attention and evaluate temporal ordering outside the current pooled score. Proposed analyses, not established results (attention-decision literature report).
- 2026-11-14: completed the currently authorized exploratory postdecision-delay pilot; do not expand this unhelpful candidate to the full cohort. Positive-gain variability is proposed, not tested. See reports/2026-11-14-response-delay-pilot.md.
- 2026-10-28: D010 pulse effects reported as right vs left (per pulse time, psychometric bias/slope bootstrap); congruency framing dropped (reports/2026-10-28-pulse-direction-by-time.md).
- 2026-10-27: exclude all trials without a response by 5 s from every analysis (V. Thakur: "both of these trials should not have been considered for any analysis"); likelihood made conditional on a response by 5 s.
- 2026-10-26: approved G4 with the bounded N105–N107 Methods patch and the order S5 assembly, S6 artwork, then panel review (D009).
- 2026-10-26: approved Discussion v1 and continuation (“approved and continue”); recorded D008 and authorized
  Introduction drafting.
- 2026-10-25: approved Results v4 narrative rewrite (“approve the revised Results”); recorded D007, returned Results
  to passed and closed the mandatory S4 midpoint review.
- 2026-10-25: approved the exact S4 three-item direct patch and waived a fourth formal review (D006); automated checks passed and first-wave sections are at midpoint.
- 2026-10-25: authorized one bounded Methods/Results v3 correction and final review beyond the neuropaper two-round default; no new analysis.
- 2026-10-25: amendment 7 (visual front end) stopped after the control-trial selection (F1 power law chosen,
  compressive); 7a not adopted; no pulse gate. Primacy analysis closed; focus on the write-up.
- 2026-10-25: revised neuropaper G3 approved as written; five-main-figure outline, 4,980-word main-text budget, mandatory S6 record and indicative title style authorized for S4 drafting.
- 2026-10-25: revised neuropaper G2 approved as written; 44-source literature gap and C010-C021 approved, with broad mouse novelty rejected and no spine change.
- 2026-10-24: G1 approved (“Looks good”); locked neuropaper spine frames relative control-model support plus failure of strong-pulse predictive transfer, with nine own-result claims approved.
- 2026-10-24: G0 approved as written; eLife is the provisional target, V. Thakur approves gates, and unpublished material remains local unless explicitly authorized.
- 2026-10-23: user chose the reduced tau_p pilot with corrected inputs v2; pilot failed its frozen criteria -> modelling stops within this plan (tau-pilot report).
- 2026-10-23: pulse follow-up implementation authorized by the user (A–E + H behavioural package; recommendation before F/G; no jobs/installs). Contract v2 frozen from metadata and task code before any effect estimate (pulse-data report).
- 2026-10-23: user requested a parallel implementation plan for the existing-data pulse follow-up. Draft saved in plans/2026-10-23-pulse-followup-parallel.md; this request did not launch analyses or authorize cluster submissions. Proposed new analyses remain exploratory and separate from the closed primacy protocol.
- 2026-10-23: user requires existing data only for strengthening the pulse thesis contribution. Literature review and diagnostic recommendations completed; no new experimental collection or modelling decision adopted (pulse-thesis-research report).
- 2026-10-23: primacy analysis stopped under amendment 6 item 8 (V. Thakur); extensions not run; model-free timing check
  deferred (optional, descriptive only); all-trial 50-rep common-model fits for reported parameters submitted.
- 2026-10-23: primacy plan amendment 6 adopted with V. Thakur's corrections: cross-validated per-mouse pulse gain,
  labelled a model revision prompted by the failed gate; null calibration + power before the timing test; no
  further model expansion. Original gate failure reported prominently.
- 2026-10-23: guess_bias free (V. Thakur; fixed costs 65.5 held-out NLL). Control trials favour the integrator over
  extrema detection (+346 NLL); no E refit (analysis log 5.8).
- 2026-10-22 (client date): user approved integration-versus-extrema discrimination as primary paper question, primacy secondary; draft established sections while Hyak jobs queue. Preserve existing confirmatory rules/order (first-draft report).
- 2026-10-23: primacy plan amendment 5 adopted by V. Thakur (strategy test: pulse-specific statistic, paired sampling SD; E's
  drift_gain refit rule; implementation-note corrections); null calibration done.
- 2026-10-23: primacy plan amendment 4 adopted (integration vs extrema detection; leak 20–200 /s; 3 SD and 6/10 mice);
  gate 1 waits for its fits and frozen predictions (plans/2026-10-23-amendment-4-extrema.md).
- 2026-10-22: primacy power issue: run the predictive check (gate 1) first; gates 2–3 rule ≥ 80% inside
  (analysis log 5.7).
- 2026-10-22: common DDM model = L0U0V1Z0G1 + fast_only guesses (strict rule 2); secondary baseline L1U1V1Z0G1;
  primacy plan amendment 3 (reports/2026-10-22-leak-urgency-diagnosis.md; analysis log 5.6).
- 2026-10-22: delayed-engagement parameter not pursued (V. Thakur).
- 2026-10-21: no second warm-start round (gaps ≤ 5.9 NLL, below noise); sz out; fast_only guess form preferred
  (reports/2026-10-21-ddm-common-model-selection.md).
- 2026-10-20: primacy analysis plan locked (primacy-analysis-plan.md, commit aeb0a22); parsimony rules agreed
  (next-steps plan).
- 2026-10-20: SC WFV inactivation excluded from the paper; separate study (V. Thakur).

## Figure 3D approved — 2026-11-18
Author selected the exponential conditional-accuracy overlay: dissemination/paper_accumulation/draft_2026-11-15/figure3_exponential_2026-11-18/figure3D_exponential.pdf. Figure3 now A–D; both A alternatives retained. Fits, data SEM, whole-mouse bootstrap diagnostics, selection audit and caption are saved. Weak-coherence tau remains poorly identified; no mechanistic tau claim. Report: reports/2026-11-18-control-accuracy-exponential.md. Combined assembly awaits final A choice.
