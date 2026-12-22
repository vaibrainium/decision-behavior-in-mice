# Methods — draft 2026-12-08

This draft corresponds to Figures 1–6 in `Figures draft.pdf`. Bracketed text marks information that is not recoverable from the current analysis repository and must be supplied from acquisition records. It should not be removed by guessing.

## Resource availability

### Lead contact

[AUTHOR TO SUPPLY: lead contact, affiliation, and email address.]

### Materials availability

[AUTHOR TO SUPPLY: whether the study generated new reagents or other restricted materials and the appropriate availability statement.]

### Data and code availability

Analysis code and derived figure-source tables are maintained in the study repository. Figure-generating notebooks produce editable SVG and publication-resolution PNG outputs from the processed trial and model-result files. [AUTHOR TO SUPPLY: public repository or archival accession, release scope for behavioral data and model inputs, license, and any access restrictions.]

## Experimental model and subject details

The principal analysis set comprised 10 mice contributing 50 accepted behavioral sessions. Mice were tested using two implementations of a head-fixed visual motion-discrimination task, referred to here by their acquisition sites (UCLA and UW). Different animals were tested at the two sites, and pulse schedules also differed between implementations. Site, apparatus, and cohort were therefore confounded, and no biological inference was made from comparisons between sites.

[AUTHOR TO SUPPLY: species/strain, genotype, sex, age or age range, animal source, housing and light cycle, water-regulation procedure, welfare monitoring, surgical and head-fixation procedures, institutional oversight committees, and protocol numbers.]

[AUTHOR TO SUPPLY: original sample-size rationale; randomization of trial conditions; and whether experimenters were blinded during acquisition, preprocessing, or analysis. Describe what was actually performed rather than adding a retrospective power calculation.]

## Method details

### Visual motion-discrimination task

Mice viewed dynamic random-dot motion and reported its perceived direction by licking the left or right response port. Signed coherence was defined as positive for rightward and negative for leftward motion. Baseline coherence took values of 0, ±9, ±18, ±36, or ±100%. A minimum viewing period of 0.3 s preceded the opening of the response window. Responses occurring from 0.3 to 5 s after motion onset were included in the main responded-trial analyses.

Response times were placed on a common motion-onset clock. In the UW implementation, the minimum viewing duration was added during preprocessing because recorded times were relative to the opening of the response window; UCLA response times were already referenced to motion onset. The 5-s analysis boundary defined the modeled response window and did not imply that every acquisition trial terminated at that instant.

On pulse trials, the baseline stimulus was briefly replaced by nominally 100% leftward or rightward coherent motion and then returned to the baseline condition. Pulse onset categories were defined from the scheduled onset: early, <0.16 s; middle, 0.16–0.32 s; and late, 0.32–0.48 s after motion onset. The UW implementation included all three categories; the UCLA implementation included early and middle pulses with onset jitter. Recorded pulse durations were approximately 67 ms at UW and 51 ms at UCLA. Ten mice contributed early and middle conditions and six UW mice contributed late conditions. Pulse identity was reconstructed from the scheduled coherence change and onset, independently of the animal's eventual response. A scheduled replacement equal to the baseline coherence was not treated as a signed change; thus, at ±100% baseline coherence, only the opposite-direction pulse constituted a physical perturbation.

[AUTHOR TO SUPPLY: monitor and acquisition refresh rates, display dimensions and viewing distance, aperture geometry, dot density, speed and lifetime, exact response-spout arrangement, reward and timeout contingencies, handling of zero-coherence rewards, and training stages and criteria. Computational replay settings below are not substitutes for acquisition settings.]

### Session and trial selection

The compiled archive contained 134,537 records from 14 mice and 298 mouse-sessions. The existing preprocessing procedure first removed correction trials and retained responses between 0.15 and 5 s for session quality control. An accepted session required at least 300 such responses and a four-parameter logistic fit satisfying lapse rate <0.25, guess rate <0.25, absolute midpoint <25 percentage-coherence units, and slope <0.5. The implementation stores the slope parameter under the historical name `var`; it is a slope and not a variance. The present study inherited this accepted-session set rather than redefining it after examining the pulse effects.

The historical control label used during session screening could label a scheduled pulse trial as control if the response occurred before pulse completion. Downstream analyses therefore reconstructed scheduled pulse status independently of response time. This distinction means that the population used for session acceptance and the scheduled-control population used in the figures are not identical definitions.

The 50 accepted sessions contained 30,045 eligible noncorrection trial records: 25,508 responses from 0.3 to 5 s and 4,537 trials without a response by 5 s. Of the latter, 4,102 had a later recorded choice and 435 had no recorded choice. Fifteen responded trials with missing or nonpositive pulse-duration information were excluded from the decision-model inputs, leaving 25,493 trials. Figure 1 control summaries and the matched control-model comparison use the same 14,014 responses retained in the original model inputs; one additional scheduled-control response in the broader descriptive table was excluded because its pulse-duration metadata were missing. Figure-specific pulse populations are defined below.

### Behavioral psychometric and chronometric summaries

For descriptive choice plots, the proportion of rightward responses was calculated separately within each mouse and signed-coherence condition. Group points are unweighted means across mice; uncertainty is the between-mouse SEM. The Figure 1 psychometric curve used the four-parameter function

\[
P(\mathrm{right}\mid c)=l+\frac{1-g-l}{1+\exp[-s(c-m)]},
\]

where \(m\) is the horizontal midpoint, \(s\) the slope coefficient, \(l\) the lower asymptote, and \(1-g\) the upper asymptote. The group curve was fit by unweighted least squares to the equal-mouse mean proportions. It was used only to summarize the observed psychometric shape and did not contribute to decision-model fitting or validation.

Response times were averaged arithmetically within mouse, signed coherence, and recorded choice direction. The group chronometric points are unweighted means of those mouse-level values. A mouse × coherence × choice cell required at least 10 responses for display, yielding 7–10 mice per point. Lines between observed response-time points are visual guides; no separate chronometric function was fit in Figure 1.

### Conditional accuracy as a function of response time

For Figure 3A, scheduled control trials were grouped by absolute coherence and response time using 400-ms bins. Accuracy was calculated within each occupied mouse × coherence × time cell and summarized as equal-mouse means and SEM. For each nonzero coherence, the descriptive curve

\[
p(t)=p_0+(p_\infty-p_0)\{1-\exp[-(t-0.3)/\tau]\}
\]

was fit to individual correct/error outcomes with a weighted Bernoulli likelihood. Each mouse contributed equal total weight within a coherence condition. Parameters were constrained to \(0<p_0\leq p_\infty\leq1\) and \(0.01\leq\tau\leq20\) s. Zero-coherence accuracy was modeled as a constant. Optimization used multiple starting values. A total of 200 whole-mouse bootstrap samples (seed 89123) was retained for descriptive parameter and curve uncertainty, although the selected panel displays the observed between-mouse SEM. These fits were not used to infer a mechanistic integration or forgetting time constant.

### Stimulus reconstruction and motion-energy input

Trial-specific dot trajectories were regenerated from stored seeds and task parameters using implementation-specific replay code. Replays extended through the 5-s model window rather than terminating at the observed response. Frames were area-averaged to a 0.5° spatial grid and represented at 60 frames/s for computation; these are replay settings and are not claimed as verified acquisition-display settings.

Motion energy was calculated using causal quadrature spatiotemporal filters and opponent-energy construction following Adelson and Bergen. The implemented spatial scales were \(\sigma_c=6^\circ\) and \(\sigma_g=3^\circ\); the temporal rate parameter was 34 s⁻¹ with 0.55-s support. Quadrature responses were squared and summed within direction, and leftward energy was subtracted from rightward energy. The opponent signal was averaged across the rendered field and calibrated separately for each task implementation to an equivalent-coherence scale. Zero padding was applied before stimulus onset and around the spatial field, so future frames did not enter the causal estimate.

The default model input combined the expected onset and pulse-related component with residual seed-dependent motion energy. Per-frame values were held constant on the 1-ms decision-model grid. Nominal-coherence candidates instead received the programmed signed-coherence sequence. Variants with free pulse weights separated the expected pulse component from the no-pulse onset and residual input and fitted either one shared pulse weight or onset-specific weights. Because trajectories were reconstructed rather than recorded from the display, motion-energy filtering was treated as an explicit sensory-input hypothesis, not as a measured neural representation.

### Decision models for control trials

The accumulation model with motion-energy input (ACC-ME) evolved between absorbing bounds at 0 and \(a\). Its starting state was \(za\). For trial \(i\), the accumulated state followed

\[
dX_i(t)=\left[g f\{M_i(t)\}+b+s_v Z_i-\lambda\{X_i(t)-za\}\right]dt+dW_i(t),
\]

where \(M_i(t)\) is the trial-specific input, \(f\) is its mapping, \(g\) is drift gain, \(b\) is drift offset, \(Z_i\) is a standard-normal draw held fixed across the trial, \(s_v\) is across-trial drift variability, and \(dW_i\) is unit-variance diffusion noise. Simulations used \(dt=0.001\) s. The matched ACC-ME control candidate used linear input, \(\lambda=0\), and no urgency. Bound crossing determined response direction, and a fitted nondecision time was added to the crossing time. Simulated response times earlier than 0.3 s were floored at 0.3 s; decisions unresolved by 5 s were outside the responded-trial likelihood.

The rapid-forgetting motion-energy model (RF-ME) used the same response components but constrained \(\lambda\) to 20–200 s⁻¹, corresponding to nominal state-decay constants of 5–50 ms before accounting for the temporal sensory filter. The extrema-detection motion-energy model (ED-ME) did not accumulate samples. At each 1-ms step it compared the noisy momentary sample with symmetric positive and negative thresholds; the threshold range was 2–5 within-step noise standard deviations and the drift-gain upper bound was 200. ACC-Coh and ED-Coh implemented accumulation and extrema detection, respectively, using the nominal-coherence sequence. These reference models omitted across-trial drift variability and fast guesses; ACC-Coh began midway between the bounds.

The matched motion-energy candidates included a fast-guess mixture. With fitted probability \(p_{guess}\), choice was drawn from a fitted right-choice probability and response time was 0.3 s plus an exponentially distributed delay with fitted mean \(\tau_{guess}\); otherwise the trial followed the decision process. The candidate set therefore tested complete accounts of choice and response time rather than decision rules in isolation.

### Simulation-based choice and response-time likelihood

Models were fit separately to each mouse using a simulation-based likelihood with an explicit choice term and a response-time term conditional on choice. Within each modeled stimulus condition \(c\), simulated responded trials supplied left- and right-choice probabilities. For each condition and observed choice \(k\), empirical response times defined nine quantile bins. The outer bin limits extended to negative and positive infinity. Cells with fewer than nine observed responses contributed the choice term but no response-time-bin term. Choice and conditional-bin probabilities used a 0.5 pseudocount per category. If a condition produced no simulated responses, it incurred a finite penalty of 20 negative-log-likelihood units per observed trial.

Writing \(n_{kc}\) for observed choice counts and \(n_{bkc}\) for observed counts in conditional response-time bin \(b\), the objective was

\[
\mathrm{NLL}=-\sum_{c,k}n_{kc}\log \widehat P(k\mid c,R)
-\sum_{c,k,b}n_{bkc}\log \widehat P(b\mid k,c,R),
\]

where \(R\) denotes a response within the analysis window. Choice and response-time terms had equal likelihood weight; no additional multiplier was applied. Conditions were defined by nominal coherence and, where applicable, scheduled pulse category. Simulations received trial-specific reconstructed inputs, but the likelihood pooled responses within condition and therefore did not score the exact pairing between one trial's random-dot trajectory and its observed response. Trials without a response by 5 s were not fit as a third outcome in these responded-only comparisons.

Parameters were optimized with differential evolution followed by bounded Nelder–Mead refinement. Saved fits used 15 simulation repetitions per input, a maximum-iteration setting of 1,000, and differential-evolution tolerances `tol = 0` and `atol = 1`. Common random draws were reused during optimization. Held-out evaluation used the common seed 12345 so that candidates were compared on matched simulation noise.

### Cross-validation, log score, and BIC

Trials were assigned to five folds within mouse using common, condition-stratified fold assignments. Each held-out fold was scored using parameters fit to the other four folds. Thus, cross-validation tested new trials from the observed mice and sessions, not generalization to unseen animals. The joint held-out score includes both terms of the likelihood above.

For Figure 3B and Figure 5B, the per-mouse held-out log score was converted to bits per trial as

\[
\mathrm{bits/trial}=-\frac{\mathrm{NLL}_{test}}{n_{test}\ln 2}.
\]

Values were then averaged equally across mice. This is an absolute base-2 joint log score; it is not a choice-only information gain relative to a null model. Higher values indicate better prediction.

BIC was calculated from independently rescored full-data fits as

\[
\mathrm{BIC}=2\,\mathrm{NLL}_{full}+k\ln(n_{full}),
\]

where \(k\) is the number of free parameters for the candidate and \(n_{full}\) is the number of fitted trials for that mouse. Figure 3B reports the equal-mouse mean BIC for the five control candidates. Figure 5B reports BIC summed across the 10 mouse-specific fits. Because the objective is a simulation-based grouped choice/quantile likelihood, BIC is described as a quasi-likelihood-based approximation rather than exact marginal evidence.

Held-out scores and full-fit BIC answer different questions. Held-out scores were used to assess predictive performance, whereas full-data fits were used for BIC, parameter summaries, and descriptive prediction curves. Lines connecting model scores are graphical guides and were not used as repeated-measures trajectories or inferential tests.

### Model recovery

Recovery analysis used fixed synthetic training and test data sets. For each of the five control candidates, two independent train/test pairs were generated on each of the 10 mice's observed control-input schedules using that mouse's fitted parameters. All five candidates were fit to each synthetic training set and evaluated on the matched independent test set, yielding 100 generated data-set pairs and 500 fits. The candidate with the lowest test NLL was recorded. Figure 3D reports counts out of 20 generated data sets for each generating model. Recovery therefore characterizes this candidate set at the fitted parameter values and observed stimulus schedules; it is not a general identifiability proof.

### Pulse-conditioned psychometric shifts

Figure 4A included scheduled pulse trials with valid responses after pulse completion and at least 0.1 s after pulse onset, using the symmetric early/middle schedule available across the 10 mice. This yielded 8,529 pulse responses. Right-choice proportions were computed within mouse and condition and then averaged equally across mice. Separate four-parameter logistic functions were fit descriptively to the equal-mouse means for leftward- and rightward-pulse trials. The displayed curves were extended from −100% to +100% coherence; portions outside the observed support for a pulse direction are extrapolations.

For Figure 4B, the same four-parameter psychometric function was fit separately to each mouse's leftward- and rightward-pulse trials using trial-count-weighted least squares. Each fit used 19 predetermined starting solutions, and the solution with the smallest weighted residual sum of squares was retained. The midpoint \(\alpha\) is the fitted \(m\) above and the slope coefficient \(\beta\) is \(s\). All 10 mouse pairs were retained. Paired differences were tested using a two-sided exact sign-flip test enumerating all \(2^{10}=1,024\) mouse-level sign assignments. Holm correction was applied across the two prespecified coefficient contrasts, \(\alpha\) and \(\beta\). Uncertainty in each mouse's fitted coefficient was not propagated into this paired test; consequently, weakly identified individual fits limit interpretation of the coefficient comparison.

### Pulse influence across onset stage

Figure 4C estimated the direction-dependent pulse shift in a joint trial-level psychometric model. Pulse onset stage was coded ordinally as early = 1, middle = 2, and late = 3. The model included categorical mouse baseline offsets and shared coherence sensitivity, asymptotes, and pulse effects. Directional influence was expressed in percentage-coherence units as half the right-pulse minus left-pulse additive-offset separation. The coefficient of ordinal stage therefore directly tested whether coherence-equivalent pulse influence changed systematically with pulse timing.

The all-available analysis contained 21,725 eligible responses from 10 mice; late pulses were available in six mice. Pointwise confidence intervals and the stage-slope test used observed-Hessian covariance with mouse-cluster CR1 correction and a t reference with 9 degrees of freedom. A leave-one-mouse-out cluster jackknife and an analysis restricted to the six mice with all three stages were retained as sensitivity analyses. The matched-six result was treated as underpowered and was not interpreted as evidence that the temporal trend was absent.

### Pulse-to-response analysis and dilution adjustment

Figure 4D used early and middle pulse strata and matched control trials. Control trials were assigned archived virtual pulse onsets, and virtual duration was set to the implementation-specific median pulse duration. Responses before the actual or virtual pulse offset and responses less than 0.1 s after onset were excluded. The analysis contained 19,313 responses from 10 mice, including 8,529 physical-pulse responses.

Responses were grouped by pulse-to-response latency. Within each latency bin, a logistic regression predicted rightward choice from mouse intercepts, categorical coherence, and pulse sign. A companion model restricted to |coherence| ≤36% estimated the linear coherence slope in log-odds per percentage-coherence unit. Dividing the pulse-sign coefficient by the coherence slope expressed the directional pulse effect as an equivalent coherence, \(\gamma\). To evaluate the simple dilution expected when a fixed pulse contribution is averaged with continuing evidence, this value was multiplied by mean response time from motion onset, \(T\), giving the displayed readout \(\gamma T\). Points were plotted at the empirical mean pulse-to-response latency in each bin.

Uncertainty was estimated using 600 whole-mouse bootstrap samples and percentile intervals. The blue overlay in Figure 4D was the descriptive zero-asymptote function

\[
y(t)=A\exp(-t/\tau),\qquad A\geq0,
\]

fit by unweighted least squares across the six displayed bin estimates, including the negative late estimate. Its pointwise band and interval for \(\tau\) were obtained by refitting the saved mouse-bootstrap curves at the observed time coordinates. This exponential summarizes the decline of the plotted behavioral estimator. Because response conditioning, decision bounds, continuing evidence, and the motion-energy filter also shape the readout, \(\tau\) was not interpreted as a unique intrinsic forgetting constant.

### Joint control-plus-pulse candidate models

The Figure 5 comparison expanded the candidate set to 42 models fitted jointly to control and pulse trials. Variants differed in sensory-input mapping, decision dynamics, across-trial drift variability, pulse weights, and contaminant-response assumptions. Input mappings included linear motion energy, the power law

\[
f(M)=\mathrm{sign}(M)|M|^{\gamma},\qquad 0.3\leq\gamma\leq3,
\]

temporal divisive normalization, and nominal-coherence sequences. Decision variants included perfect integration, leaky accumulation, urgency, leak plus urgency, an urgency-gating parameter region, and extrema-based alternatives. Other candidates removed drift variability, fitted shared or onset-specific pulse weights, changed the fast-guess formulation, or reproduced published nominal-coherence implementations. The set was assembled to test mechanistic alternatives and was not a balanced factorial design; the branch diagram in Figure 5B organizes model construction and is not an evolutionary tree.

In ordinary urgency variants, the bound-crossing variable was

\[
Y(t)=za+[X(t)-za](1+ut),
\]

with \(-0.15\leq u\leq2\) s⁻¹. Leak pulled the accumulated state toward its starting point with \(0\leq\lambda\leq5\) s⁻¹. The winning all-trial candidate combined a power-law motion-energy mapping, leak, urgency, across-trial drift variability, and the fast-guess mixture. Candidate rows were ordered by equal-mouse held-out bits per trial; BIC was shown in the same row order. Both criteria selected this candidate, but the model-space comparison does not establish that its particular mathematical implementation is biologically unique.

### Direct predictions from the selected all-trial model

Figure 6 used the saved full-data parameters and simulations of the winning joint model. No psychometric function was fit to the model outputs. Choice probabilities and choice-conditioned mean response times were computed directly at the tested coherences for each mouse and then averaged equally across mice. Observed uncertainty is the between-mouse SEM; model parameter uncertainty is not shown.

For pulse panels, early, middle, and late predictions and observations were first collapsed within each mouse and pulse direction using the observed number of trials in each timing condition as weights. Equal-mouse means were then calculated. This prevents timing cells from being treated as independent replicates but intentionally removes the temporal structure tested in Figure 4. Because the selected model was fit to the same joint control-plus-pulse data domain, Figure 6 is a descriptive full-fit check. Its curves must not be described as a second held-out test.

## Quantification and statistical analysis

The mouse was the independent unit for group summaries and population inference. Unless otherwise stated, group points are unweighted means across mice and uncertainty bands are ±1 between-mouse SEM. Whole-mouse bootstrap procedures resampled animals rather than individual trials. The Figure 4B paired tests used exact sign flips at the mouse level, with Holm correction across the two parameter contrasts. The Figure 4C timing test used cluster-robust covariance with mouse clusters and a t reference based on the number of clusters. Figure 4D used percentile intervals from 600 whole-mouse bootstrap samples. All p values were two sided.

The model comparisons are predictive and information-criterion comparisons rather than null-hypothesis tests between every candidate pair. Fine score differences were interpreted in light of Monte Carlo evaluation noise. Non-significant sensitivity estimates were not treated as proof of equivalence. Follow-up model variants and pulse analyses were developed during the analysis process and are described as exploratory rather than prospectively preregistered.

Analyses were performed in Python using NumPy, pandas, SciPy, Matplotlib, and project-specific simulation code. [AUTHOR TO SUPPLY OR FREEZE FROM THE FINAL ENVIRONMENT: Python and package versions, operating system or compute environment, and permanent code commit identifier.]

