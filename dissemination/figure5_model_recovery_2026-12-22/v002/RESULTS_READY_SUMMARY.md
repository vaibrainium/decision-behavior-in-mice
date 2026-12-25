# Figure 5 model recovery: preliminary primary results

Model recovery and parameter recovery are reported separately.

## Model recovery
- Power L+U was recovered in 6/20 synthetic test datasets (30.0%; mouse-level 95% BCa 10.0%–60.0%).
- Power U was recovered in 4/20 synthetic test datasets (20.0%; mouse-level 95% BCa 5.0%–35.0%).
- Power L was recovered in 6/20 synthetic test datasets (30.0%; mouse-level 95% BCa 15.0%–45.0%).
- Linear L+U was recovered in 11/20 synthetic test datasets (55.0%; mouse-level 95% BCa 50.0%–75.0%).
- Power UGM was recovered in 8/20 synthetic test datasets (40.0%; mouse-level 95% BCa 20.0%–60.0%).
- Norm L was recovered in 6/20 synthetic test datasets (30.0%; mouse-level 95% BCa 10.0%–60.0%).

- Frequent confusion: Power U was labeled Power L+U in 7/20 pairs; the generating-minus-confused score gap averaged 5.251e-05 bits/trial.
- Frequent confusion: Power L was labeled Power L+U in 6/20 pairs; the generating-minus-confused score gap averaged 0.00172 bits/trial.
- Frequent confusion: Power L was labeled Norm L in 5/20 pairs; the generating-minus-confused score gap averaged 0.006242 bits/trial.
- Frequent confusion: Power L+U was labeled Linear L+U in 5/20 pairs; the generating-minus-confused score gap averaged 0.001032 bits/trial.
- Frequent confusion: Norm L was labeled Power L+U in 5/20 pairs; the generating-minus-confused score gap averaged -0.003093 bits/trial.

## Leak and urgency parameter recovery
- Power L+U λ: mouse-averaged bias 0.208 (95% BCa 0.0934–0.427); mean absolute error 0.29; 0/20 refits near a bound.
- Power L+U u: mouse-averaged bias 0.0188 (95% BCa -0.06–0.0543); mean absolute error 0.074; 0/20 refits near a bound.
- Power UGM λ: mouse-averaged bias 0.148 (95% BCa 0.0502–0.272); mean absolute error 0.2; 11/20 refits near a bound.
- Power UGM u: mouse-averaged bias 1.68 (95% BCa -0.0754–6.88); mean absolute error 1.81; 14/20 refits near a bound.

- Power L+U paired λ/u errors had Pearson r=-0.03 across 20 pairs; treat this as descriptive because replicates share mice.
- Power UGM paired λ/u errors had Pearson r=0.36 across 20 pairs; treat this as descriptive because replicates share mice.

## Absent-component diagnostics
- With leak_rate absent under Power U, the full model estimated it at an equal-mouse mean 0.87; the full model won 7/20 pairs.
- With time_constant absent under Power L, the full model estimated it at an equal-mouse mean 0.0852; the full model won 6/20 pairs.
- For Power L+U-generated data, Power U won 2/20 pairs.
- For Power L+U-generated data, Power L won 2/20 pairs.

Conclusions are conditional on the ten observed stimulus schedules, the saved full-data parameter values, two simulated train/test pairs per mouse and family, and the registered simulation/fit settings.

## Two-dimensional profile diagnostic

- Power L+U: 4/49 fixed λ-u pairs were within 2 training-NLL units of the grid optimum; their λ span was 1.12 s⁻¹ and u span was 0.758 s⁻¹.
- Power UGM: 9/49 fixed λ-u pairs were within 2 training-NLL units of the grid optimum; their λ span was 1.4 s⁻¹ and u span was 37.7 s⁻¹.

Both grids used PSUIM10 datasets selected for large recovery errors. For Power L+U, the two grid points within 2 NLL units of the best held-out score had the same urgency (0.390 s⁻¹) and different leak rates (1.686 and 2.248 s⁻¹). The best training-grid point had leak 0.562 s⁻¹ and urgency 0.390 s⁻¹. These results show sensitivity to which responses were fitted or scored and give little evidence for a diagonal leak–urgency tradeoff that persists on held-out data. For Power UGM, at the minimum allowed leak of 2.0 s⁻¹, urgency values of 15.1, 22.6 and 37.7 s⁻¹ were all within 2 held-out NLL units of the grid optimum, consistent with weak urgency resolution in that dataset.

The best fixed-grid training objectives were lower than those of the corresponding unrestricted self-refits by 5.10 NLL units for Power L+U and 1.23 for Power UGM. This discrepancy limits interpretation of the profile shape as pure parameter uncertainty. The 2-NLL cutoff describes score differences on the sampled grid. These selected datasets cannot establish cohort-wide parameter identifiability.
