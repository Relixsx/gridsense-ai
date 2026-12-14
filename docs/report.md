# When oil sensors disagree
! Physics-guided six-hour forecasts under seasonal shift and sensor bias
## Abstract
How much does a learned temperature forecast buy over carrying the last observation forward? We tested six approaches on hourly measurements from a naturally cooled transformer in Norway. Each prediction used only information available at its forecast origin. We trained on January through August 2024, selected in September, calibrated intervals in October and evaluated 1,392 windows in November and December.
@headline
The validation winner, trend ridge, reduced average absolute error by just 0.015 °C against persistence on the final period. A paired block interval included zero. Adding thermal features narrowed the error slightly. A three-coefficient heat-balance model recorded the lowest test error despite placing fifth in September. Model rankings changed with season.
## What a second sensor adds
An operator looking at an unusually warm reading needs context. A deviation from an expected trajectory can focus attention on the right time window. Here, a fixed interval intended to cover 90% of readings covered 85.6%. A simulated 2 °C sensor offset drove coverage down to 24.1%. An exploratory bottom-oil check cut heat-model error by 47.9% under a +2 °C top-only offset, but degraded accuracy when both sensors shifted. The test isolates simulated input corruption. Actual equipment events remain unlabelled.
! Research prototype  /  14 December 2026
Project direction by Lateef Oluwatobi Olatunji. AI-assisted investigation, software, benchmark and writing. This technical report has not undergone peer review. No TCN measurements or institutional endorsements are involved.
---
# What can the data establish?
## Engineering context
Winding losses release heat into the oil. Heat rejection depends in part on the temperature difference between the equipment and its surroundings. Thermal inertia delays the response to load and weather. An oil reading can therefore stay high after the current falls. Changes in the measured temperature may also come from a sensor, a change in the environment or a change in cooling.
Hydro-Québec’s monitoring account [3] describes an elevated temperature residual followed by independent dissolved-gas evidence. That sequence illustrates why an engineer needs more than a single warning. This study has neither a maintenance register nor adjudicated events. We evaluate the quality of an expectation that might inform review.
## Prior approaches and the gap
Bærug and colleagues [1, 2] model thermal and mechanical behaviour using detailed equipment properties. Their validation of clamping force concerns a different response variable. Tylavsky and colleagues [4] show how inconsistent field data affect a thermal model. Luo et al. [5] adapt a state estimator using two transformers and shorter sampling intervals. Their errors cannot be ranked against a six-hour forecast on this asset.
A practical question remains for a small deployment. With three measured channels, no future weather and no certified equipment parameters, how robust is a learned six-hour change when a model selected in autumn meets winter conditions?
## Hypotheses and controls
H1. The validation-selected ridge model reduces test mean absolute error (MAE) relative to persistence. H2. Adding current-squared and thermal-memory terms improves on the same ridge pipeline with trends and time of day. H3. An interval fixed in October remains close to 90% coverage through December. These are engineering hypotheses for this retrospective study. No prospective registration was made.
! Scope of evidence
MAE weights each valid forecast equally. A 0.01 °C difference can be detectable in a data analysis without having any useful maintenance value. No minimum operationally significant difference has been established.
---
# A timeline with two gaps
## Measurement source and rights
The SINTEF Energi AS release [1] contains 2024 observations from one 40 MVA ONAN transformer in southern Norway. Oil and air circulate naturally. We use the measured file only. We exclude calculated thermal outputs, winding channels, voltage and clamping data. The original forecast channels are top oil and ambient air in °C and current in A. The timestamp has no explicit offset. The clock features use the published hour as recorded.
@dataset
The year contains 8,784 possible hourly timestamps. There are 8,592 distinct rows and no missing retained values within those rows. Interruptions remove 144 and 48 hours. We reconstruct the hourly grid and reject incomplete 13-hour windows. Neither lagged features nor future outcomes cross a gap or partition boundary.
## Experimental partitions
@split
At origin t, the history spans t−6 through t. The target is measured top oil at t+6. Windows slide one hour within each block. Overlap within a split increases dependence, so 1,392 predictions do not represent 1,392 independent trials. Splitting the raw timeline first prevents reuse of the same timestamps across partitions.
## Seasonal confounding
The whole-record correlation between current and top oil is −0.843. For current and ambient it is −0.844. For current and oil rise above ambient it is +0.344. Cold periods also tend to be high-current periods [2]. These descriptive correlations do not identify the effect of increasing current. No full-year statistic enters a fitted predictor.
---
# From heat flow to a forecast
## A constrained baseline
For a single bulk oil temperature T, let A denote ambient, I current, C thermal capacitance and R thermal resistance. Approximate generation by a constant plus a resistive term. Hold the forcing fixed across the forecast horizon h.
! C dT/dt = P₀ + r I² − (T − A)/R
Integration gives b = 1 − exp(−h/RC) and ΔT = b RP₀ + b(A − T) + b Rr I². With h = 6 hours, bounded least squares learns a constant, an exchange coefficient in [0,1] and a nonnegative squared-current coefficient. The fit gives 4.051 °C, 0.305 and 0.000364 °C/A² respectively. These effective terms absorb unknown losses, changing inputs and modelling error. They do not identify individual physical constants.
## Three matched regressions
Each ridge model predicts the change from current oil temperature. Minimize the sum of squared change residuals plus 10 times the squared coefficient norm, excluding the intercept. Use training means and population standard deviations only. Raw ridge uses T, A and I. Trend adds their six-hour changes and sine and cosine of the recorded hour over 24 hours.
Thermal ridge adds I² and two weighted means, one of I² and one of T − A. The seven weights are proportional to exp(−lag/3) with lag in hours. The three-hour scale is a fixed modelling choice. The extra terms describe approximate heating and cooling memory. No neural network or physical residual loss is used.
## Nonlinear and naive checks
An 80-tree random forest fits the same change target with all 11 features, a maximum depth of nine, at least 12 examples per leaf and seed 1412. Persistence predicts zero change. Both receive the same forecast origins. Selection among portable additive ridge models uses September MAE. Trend also won September across all six methods.
---
# The ranking reversed
@ranking
## How large are the differences?
Subtract the comparator’s absolute error at each origin and resample the paired differences in fixed three-calendar-day bins. Draw 21 bins with replacement 5,000 times using seed 1412. Compute each mean from the sampled sums and counts, allowing partial bins. The middle 95% of simulated means gives an approximate uncertainty interval conditional on this time series.
@paired
The selected model’s improvement over persistence is inconclusive. Adding thermal features helped a little in the final period even though it marginally hurt validation MAE. The constrained baseline’s much larger improvement is exploratory because its unusual ranking was noticed on the test split. No model was reselected using the test outcomes.
## Sensitivity and limits
The trend-minus-persistence interval is [−0.103, 0.068] °C with daily bins and [−0.090, 0.075] °C with seven-day bins. Dependence across bin edges, few independent weather regimes and a single unit limit interpretation. There is no multiplicity adjustment. The comparisons describe this partition, without a fleet-level inference.
---
# When uncertainty breaks
## A fixed October interval
For each ridge fit, sort 732 absolute October errors. Use rank ceil(733 × 0.90) = 660, counting from one. Add and subtract this value from each forecast. Trend’s half-width is 1.172 °C. The exchangeability assumption behind ordinary split conformal coverage [6] is doubtful with overlapping windows and seasonal drift [7]. Coverage is measured empirically.
@stress
The selected model missed 201 times, including both hot and cold deviations. November coverage was 86.7% and December coverage was 84.4%. The model’s December MAE of 0.734 °C exceeded persistence at 0.653 °C. Under the exploratory heat model, an October radius of 1.408 °C covered 93.5% overall. Its wider interval is part of the tradeoff.
## Artificial sensor interventions
Apply independent zero-mean Gaussian noise with standard deviations 0.5 °C for each temperature and 1 A for current, using seed 1412 per window collection. Separately, shift all oil inputs by 2 °C or multiply all current inputs by 1.2. Targets stay unchanged. Each trial is synthetic. Overlapping windows receive separate noise draws in the noise trial.
An absent latest current causes all 1,392 predictions to be withheld. The range guard rejects seven current-scaled cases. It accepts every oil-offset case, despite poor coverage. Marginal range checks miss plausible but biased readings. Future work should compare delayed rolling calibration with a fixed band, updating only when the outcome is available.
---
# A miss worth inspecting
@trace
## 31 December 2024, 14:00 forecast origin
Oil measured 17.12 °C. Trend ridge forecast 17.19 °C at 20:00, with bounds 16.02 and 18.36 °C. The eventual reading was 12.60 °C, an absolute error of 4.59 °C. The heat model also overshot, forecasting 16.95 °C. The test used no post-origin information. These observations alone do not identify a physical cause.
## A second look at model selection
After observing the test reversal, we reran the fixed pipelines on earlier expanding training windows. For each month from May through September the training set ended on the previous month’s last day. The random forest led in May, June and August. Thermal ridge narrowly led in July, and trend ridge led in September. The data overlap the development period. This exploration adds context, without providing an independent replication.
! A useful next experiment
Freeze the heat and ridge models before receiving measurements from another asset. Include hot weather with high load, measure MAE separately after abrupt current changes and record interval width and consecutive misses. For diagnosis, first obtain independent event timestamps and define alert persistence, false warnings per asset-month, event recall and lead time.
---
# A second view of the oil
## Can disagreement reveal a bad input?
A forecast anchored to the latest oil measurement inherits some of its error. In the fitted heat model the multiplier is 1 − 0.305 = 0.695. A constant +2 °C input offset therefore shifts every six-hour prediction upward by 1.39 °C. The earlier range check missed every such offset. Could the independently recorded bottom-oil channel help?
## Estimate the top-to-bottom gradient
This follow-up uses the measured bottom-oil temperature B in °C, present at every observed timestamp. It adds a fourth channel to the original three. Fit a second ridge regression on January–August to estimate the instantaneous difference T − B. Input order is B, ambient air A, current I, I², six-hour changes in B and A, and the seven-reading mean of I². Use training-only standardized features and the same penalty of 10. No top-oil measurement enters the auxiliary features.
! Estimated top oil U = B + fitted gradient
Compute the absolute discrepancy |T − U| in October. The 726th smallest of 732 scores sets a 99% empirical cutoff of 1.686 °C. At each origin, substitute U in the heat equation only when the discrepancy exceeds this cutoff. Keep both readings visible for investigation. The baseline forecast and all measurements remain unchanged in the main replay.
## Why this is exploratory
The winter ranking was already known when the heat predictor was chosen for this experiment. October supplies both the discrepancy cutoff and forecast calibration, so there is no independent calibration guarantee for the revised pipeline. The 99% cutoff was chosen to limit substitutions on reference data. It has no validated safety interpretation.
## What a disagreement could hide
The sensors observe different physical locations. A changing internal gradient, an unusual weather transition or a true thermal event could generate the same discrepancy as a faulty probe. Replacing a real temperature excursion could conceal useful evidence. Only a parallel research estimate is justified.
---
# One biased probe or two?
## Artificial input interventions on measured histories
Hold every outcome at its recorded value. Shift the top input by a fixed offset, or shift both oil channels equally. The latter preserves the measured gradient. The ramp grows from zero to +2 °C across evenly spaced forecast indices, skipping absent hours. The reference series is treated as observed, with no claim that its sensors were perfect.
@offsets
## A useful gain with an important exception
At +2 °C on the top channel alone, MAE fell from 1.535 to 0.800 °C. The paired three-day block interval for the change was [−0.851, −0.625] °C. At +1 °C the interval crossed zero [−0.102, +0.012]. Small errors slipped through the cutoff more often. The larger gain at +3 °C reflects easier detection.
With no injection, 18 of 1,392 readings triggered substitution. The resulting MAE difference was −0.001 °C [−0.009, +0.006]. These flags are disagreements, not proven false alarms. Simultaneous +2 °C offsets triggered only 39 substitutions, and accuracy worsened slightly. A shared reference error can leave the two readings in apparent agreement.
## A stronger comparator
Always using the bottom-derived estimate gave 0.627 °C MAE on unchanged inputs. That same value applies to every top-only shift because this predictor ignores the top channel. It beats the conditional switch at +2 °C but loses on unmodified data. Choosing between them requires evidence on how frequently each sensor fails.
---
# How much uncertainty to show
## Calibration with a six-hour delay
The cross-checked heat forecast used a fixed October radius of 1.408 °C. For comparison, a moving interval uses the last 168 available absolute errors, starting with October. A forecast made at noon enters the update at 18:00, once its outcome is observed. Rank 153 supplies the new radius. The window counts available forecasts, so it spans longer than a week across gaps.
@uncertainty
The interval score adds the width to 20 times the distance outside the nearest bound, with zero penalty inside. This is the symmetric 90% interval score. Smaller values favour narrower bands and penalize severe misses. The rolling band reduced width by about 14% and moved empirical coverage nearer 90%, yet its average penalty more than offset that gain. We retain the fixed baseline for the original replay.
## Where adaptation falls short
The moving-window comparison uses unchanged readings. In real monitoring, later measurements used for scoring could carry the same bias as the inputs. That feedback could make a poor forecast appear accurate. Under the shared offset experiment, the fixed cross-check interval covered just 42.0% against the unshifted reference. Reliable calibration requires an external check on the target itself.
## A prospective validation protocol
Freeze both predictors, thresholds and interval methods. Recruit additional assets with verified sensor calibration and independent maintenance records. Separate training and test assets. Evaluate high ambient temperature and high current together. Score each sensor issue once, measure delay to first review and report warnings per asset-month. Include real hot excursions to test whether substitution conceals them.
! Decision for this release
Display both estimates for comparison. Keep the unmodified trace for human review. A second measurement helps with isolated bias, but cannot establish which sensor is right or whether a real equipment event occurred.
---
# Reproduction and sources
## Recreate the release
From the source root use Python 3.12, install requirements-training.txt and run python train.py followed by python explore.py and python robustness.py. See docs/guard.csv for the auxiliary predictions and rolling widths. Run bash verify.sh with Node available. The benchmark uses a checksum-pinned copy of Barug2025_sensordata.csv. See docs/forecasts.csv for every test origin. The environment and numerical checks are recorded in docs/tests.txt.
The website evaluates numeric coefficients in the browser. The optional Python WSGI endpoint returns the same terms and interval. For a ridge prediction, each term is coefficient × standardized feature. Add these terms and the intercept to the latest oil reading. Their exact sum explains the model, with no causal interpretation. A separate, uncalibrated simulation illustrates an idealized heat step.
## References and access
[1] Bærug, Madshaven & Espedal (2025). Supporting data for thermomechanical modelling of clamping force in power transformer in operation. SINTEF Energi AS. CC BY 4.0. doi.org/10.5281/zenodo.17223516
[2] Bærug, Madshaven, Espedal & Jaufer (2026). Thermomechanical Modeling of Clamping Forces in Power Transformers With Field Data Validation. IEEE Transactions on Power Delivery. doi.org/10.1109/TPWRD.2026.3706135
[3] Picher et al. Development and implementation of transformer condition monitoring models for the interpretation of sensor and SCADA data. CIGRE Science & Engineering 027, section 6. Full link in docs/literature.md.
[4] Tylavsky, Mao & McCulla (2006). Transformer Thermal Modeling Improving Reliability Using Data Quality Control. IEEE Transactions on Power Delivery. PSERC author copy linked in the evidence review.
[5] Luo et al. (2024). Adaptive filter study of transformer top oil. Frontiers in Energy Research. doi.org/10.3389/fenrg.2024.1440338
[6] Angelopoulos & Bates. A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification. arxiv.org/abs/2107.07511
[7] Gibbs & Candès. Adaptive Conformal Inference Under Distribution Shift. arxiv.org/abs/2106.00170
