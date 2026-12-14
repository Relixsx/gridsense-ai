# What a transformer temperature forecast can tell an engineer

**GridSense AI · Evidence review · 14 December 2026**

A transformer can carry more current on a colder day and still run cooler. A model that learns this association could make a serious mistake if asked to extrapolate to heavy loading on a hot day. The question for this release is whether information about heating and cooling helps forecast a measured temperature beyond simply carrying its latest value forward. A second question is how often the forecast interval misses.

This is a targeted review of publicly accessible methods, datasets and product documentation. The reported numbers below belong to their respective studies. Equipment, forecast horizon, input availability and evaluation procedures differ. A comparison of published errors across those settings would be misleading. No proprietary algorithm, paid standard, third-party experiment or vendor performance claim was independently validated.

## 1. What the measurements support

**Selected source.** Håvard Bærug, Inge Madshaven and Camilla Espedal, [Zenodo v1.0](https://doi.org/10.5281/zenodo.17223516), © 2025 SINTEF Energi AS, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The record separates sensor measurements from derived thermal calculations. Only the sensor file supplies the evidence here. GridSense selects channels and windows, computes features and presents derived results. The record concerns one operating 40 MVA transformer with natural oil circulation and natural air cooling (ONAN) in southern Norway during 2024. It provides no adjudicated catalogue of fault events.

The measured CSV matched the publisher's MD5 checksum `5d81840a2f901f04fded98c3e1097b6e`. Its 8,592 timestamps are unique. The two interruptions remove 144 and 48 hourly positions from a leap year of 8,784 hours. Current (A), ambient and top-oil temperatures (°C) are complete in the rows present. Each hot-spot column lacks three readings, and each clamping channel lacks 1,162. Dropping rows for every unused channel would discard useful evidence. A shift by row number alone can pair observations days apart.

**A test of physical intuition.** Across these measured rows, Pearson correlation between current and top-oil temperature is −0.843. Current also correlates with ambient temperature at −0.844. Subtract ambient from top oil and the correlation of current with that rise becomes +0.344. This sign change is consistent with seasonal confounding. Neither correlation estimates the effect of changing current. This whole-record description is for interpreting the measurements only. Its values must stay out of preprocessing, hyperparameter selection and inference.

After acquiring the sensor file, reproduce the check from the project root with pandas installed.

```python
import pandas as pd

d = pd.read_csv("data/sensor.csv", parse_dates=["Timestamp"])
assert d.Timestamp.is_unique and d.Timestamp.is_monotonic_increasing
print(d.Timestamp.diff().value_counts())
print(d.isna().sum())
i, a, t = (d[k] for k in ("Current [A]", "Ambient [degC]", "Top oil [degC]"))
print([round(i.corr(y), 3) for y in (t, a, t - a)])
```

### Alternatives screened

| Candidate | Evidence available | Decision |
|---|---|---|
| [Zhou et al., ETT-small](https://github.com/zhouhaoyi/ETDataset) | Repository describes two Chinese stations with processed load channels and oil temperature, including hourly exports. The [licence](https://github.com/zhouhaoyi/ETDataset/blob/main/LICENSE) includes CC BY-ND 4.0 terms. | Useful for a separate forecasting exercise. The listed inputs lack an explicit ambient channel and directly comparable winding current. Avoid pooling records or distributing transformed data under a different licence. |
| [Shutenko and Kulyk, Mendeley Data v1](https://doi.org/10.17632/x22y4s9fks.1) | CC BY 4.0. Five gases in ppm and identified fault type from 25 Ukrainian transformers. The catalogue does not establish a repeated hourly thermal series or independent inspection procedure for each label. | A useful teaching set for dissolved gas analysis (DGA). Twenty-five assets offer little room for rare-class testing, calibration and independent replication. The labels cannot be transferred to the Norwegian asset. |
| [Rayan, DGA database](https://github.com/bmrayan/dgadb) | The README describes research and educational terms with commercial restrictions. Its suggested citation still contains an author placeholder. | Trace the original labels, possible source overlaps and reuse terms before building a classifier. No records used. |

Only the selected file was audited row by row. Alternative dataset descriptions above reflect their documentation. No extra dataset was treated as independent validation.

## 2. Thermal models and condition monitoring

### Physical reference for this asset

[Bærug, Madshaven, Espedal and Jaufer, IEEE Transactions on Power Delivery, 2026](https://doi.org/10.1109/TPWRD.2026.3706135) · [Accessible author manuscript](https://www.researchgate.net/publication/407501225_Thermomechanical_modelling_of_clamping_forces_in_power_transformers_with_field_data_validation), §§ III–V, Eq. 12, Table II.

The authors coupled thermal masses and heat-transfer resistances to a mechanical model. They used transformer design, material parameters and heat-run evidence to estimate changes in winding clamping force. Their winding-loss equation includes squared per-unit load and temperature corrections. The authors report typical load around 10–30% of nominal and higher loading in winter. They obtained a 6.6 kN mean absolute error (MAE) for daily mean clamping force and reported excessive sensitivity to changes in the driving conditions. Their thermal model also yielded 1.0 K top-oil MAE against observations. That comparison used a model driven by operational conditions. A prospective forecast with unknown future inputs answers a different question.

The measurements and calculated series are public. Complete reconstruction of the mechanical model would require more than the sensor CSV. Squared current can represent part of resistive heating under approximately constant resistance. Its unit is A². Converting to watts requires the relevant resistance and winding configuration. Oil rise over ambient represents a potential for heat transfer. These features provide physical motivation without identifying device constants, reproducing the full thermal network or validating overload behaviour.

**From physical assumptions to a falsifiable baseline.** Suppose a single bulk temperature follows `C dT/dt = P₀ + r I² − (T − A)/R`. If ambient temperature A, current I and the effective parameters stay fixed over horizon h, integration gives

```text
ΔT = b (A − T) + b R P₀ + b R r I²
 b = 1 − exp(−h / (R C))
```

With positive thermal resistance R and capacitance C, b lies between zero and one. This motivates the signs and bounds of the three regression coefficients in the heat-balance comparison in `train.py`. The constant and current terms combine multiple properties. They cannot separately identify winding resistance or thermal capacity. Over six hours the observed current and weather can change substantially. Fit errors therefore include future input changes, sensor errors and model approximation. Testing learned features against this compact approximation asks a stronger question than comparison to persistence alone.

### What to compare and what can fail

| Study and access | Experimental design and reported finding | Implication and reproducibility limit |
|---|---|---|
| [Tylavsky, Mao and McCulla, IEEE Transactions on Power Delivery, 2006](https://documents.pserc.wisc.edu/documents/publications/papers/2007_general_publications/dataqualitycontrol.pdf), Tables II–V and appendix | A linear thermal model used field measurements including 15-minute top-oil observations. The authors fitted models on ten-day blocks, compared errors within and across blocks, and screened inconsistent subsets. They report 35–50% improvement in coefficient reliability and 7–11% lower prediction error under their definitions. | Judge models across time blocks, check gaps first and retain difficult valid test cases. Choosing test exclusions by their errors would bias a forecast benchmark. The paper describes the procedure. The original utility stream was not acquired. |
| [Picher et al., Hydro-Québec, CIGRE Science & Engineering 027](https://cse.cigre.org/cse-n027/d1-development-and-implementation-of-transformer-condition-monitoring-models-for-the-interpretation-of-sensor-and-scada-data.html), §6 and Figs. 5–6 | A per-transformer nonlinear autoregressive network used load and ambient history with mean squared error. The authors discuss an analysis spanning 54 assets and over 140 transformer-years. Performance degraded after abrupt load changes. In a cooling incident, elevated oil residuals were followed by a gas warning and maintenance feedback. | A surprising forecast error warrants checking measurements and independent evidence. Cold-oil viscosity and unfamiliar load changes offer competing explanations. The account supplies neither a reusable labelled fleet nor a transferable false-alarm rate. |
| [Luo et al., Frontiers in Energy Research, 2024](https://doi.org/10.3389/fenrg.2024.1440338), §§4–5 and Table 4 | Two 50 MVA ONAN units, 15-minute load and interpolated hourly weather. An adaptive extended Kalman filter updated thermal states and noise estimates. The reported 15-minute root mean squared errors (RMSE) were 0.181 and 0.178 K. Varying initial observation noise affected the conventional filter more in the day-ahead experiment. | A useful low-cost dynamic comparator when the thermal parameters are available. Interpolated weather needs a time-of-availability audit. Small errors relative to a stated ±1 °C probe accuracy describe agreement with readings. The underlying true temperature remains uncertain. No complete reproduction package was verified. |
| [Wang et al., Scientific Reports, article in press, 12 December 2026](https://doi.org/10.1038/s41598-026-83827-2), prediction protocol and Tables 3–4 | A first-order thermal recurrence plus recurrent residual correction and lag attention used 304,397 parameters. Purged chronological splits on two units, one training seed, 15-minute step, known target-time load and ambient. On the 110 kV asset the hybrid beat persistence in MAE (0.1450 vs 0.1872 °C). On the 220 kV asset persistence won (0.1275 vs 0.1776 °C), with nearly equal RMSE. | A model can outperform a fixed physical reference while losing to the latest measurement. Include persistence at precisely the same origins and withhold future sensor values. Access to the study data requires a request. |
| [Data-driven vs traditional approaches to power transformer’s top-oil temperature estimation, Results in Engineering, 2026](https://doi.org/10.1016/j.rineng.2026.110645), abstract and availability statement only | The authors compare neural networks, TiDE and temporal convolutions with a loading-guide model on operational observations. They report improvement and use quantile regression for conditional temperature bands. | Conditional widths are a plausible next experiment. No numerical ranking or coverage claim is imported because the full evaluation protocol was not verified. Data are offered on request. |

## 3. Intervals under changing conditions

[Angelopoulos and Bates, §§2, 4 and 5, Fig. 15](https://arxiv.org/pdf/2107.07511) describe calibrating a prediction set with held-back scores. For absolute errors, rank `ceil((n + 1)(1 − α))` among n calibration errors supplies a symmetric half-width when that rank exists. The usual finite-sample marginal guarantee relies on exchangeability. Consecutive transformer readings share thermal history, and seasonal shifts can change residual distributions. In their Yandex weather example, a moving window of normalized scores recovered faster after a change than an unweighted reference. The authors also explain why their example lacks a computable formal coverage bound. The paper includes worked algorithms. Its weather result motivates a stress test on transformer data.

[Gibbs and Candès, §§2–4, Proposition 4.1](https://arxiv.org/pdf/2106.00170) adapt the target miscoverage level after misses using a feedback update. Their example uses financial volatility and a GARCH predictor. Their bound concerns the long-run frequency of errors under the stated update. It does not promise a narrow interval or reliable coverage at any one loading level. A follow-up experiment could compare fixed, rolling and adaptive widths on a new time block, updating only once each forecast target becomes observable. Report width, coverage, consecutive misses and the share of forecasts withheld. A nominal 90% band does not quantify the probability that the equipment is healthy.

## 4. How commercial systems use evidence

These are manufacturer descriptions of capabilities, with no endorsement or independent assessment of accuracy, savings or field reliability.

| System | Publicly documented workflow | Boundary for this prototype |
|---|---|---|
| [Siemens Energy, Transformers digitalization](https://assets.siemens-energy.com/dam/145e739d-8fb2-411a-b439-b3e2007487be/2026_01_27__Transformer_brochure_v02-pdf_Original%20file.pdf#page=6) | Combines oil, winding and ambient channels with optional gas, moisture and bushing monitoring. A mounted panel supports local or cloud processing and remote dashboards. | Distinguish sensor traces from model outputs. A calibrated asset model and instrumentation are prerequisites for an operational digital twin. |
| [Hitachi Energy, TXpert Hub](https://www.hitachienergy.com/us/en/products-and-solutions/transformers/the-txpert-ecosystem/txpert-hub) | Integrates sensors for new and retrofit equipment, tracks relationships and trends, and exposes configurable thresholds. Available functions depend on equipment design and package. | A prediction interval is learned from residuals. An operating threshold is an engineering decision tied to a specific asset. Show their meanings separately. |
| [Schneider Electric, EcoStruxure Transformer Expert H₂ kit](https://productinfo.se.com/ete-sensor/ecostruxure-transformer-expert-installation-and-commissioning-guide/English/ETE_Sensor_H2%20Kit%20%28CPT%29_DD01019360.xml) | The documentation pairs oil and ambient sensors to compute temperature rise and describes dedicated hydrogen and vibration measurements. | The temperature difference is feasible here. Hydrogen and vibration assessment would require additional channels. |
| [GE Vernova, Kelman MULTITRANS](https://www.gevernova.com/electrification/automation/transformer-monitoring/kelman-multitrans) | A dedicated instrument monitors nine gases and moisture across a bank of three single-phase units. Configurable alarms can accelerate sampling. | Gas-specific diagnoses require oil chemistry evidence. A fixed hourly replay cannot replicate event-triggered acquisition. |

### Open implementations and practical limits

[Alliander’s transformer thermal model](https://github.com/alliander-opensource/transformer-thermal-model) exposes a loading-guide implementation for top-oil and hot-spot temperature from specifications, load and ambient profiles. Its example requires quantities such as rated current and separate losses. An honest comparison would establish the measurement side and ratings and feed both models information available at the forecast origin. Inserting plausible nameplate defaults would create an artificially weak physical baseline.

[ThingsBoard](https://github.com/thingsboard/thingsboard) shows how device provisioning, telemetry, trend displays and alarm rules fit together. A public research demonstration can omit device registration, persistent telemetry and notification infrastructure. A small exported predictor permits replay without continuous connectivity to a substation. This lowers the software burden. It cannot replace the cost of good sensors, validated timestamps and maintenance records. These two repositories were inspected through documentation, with no installation, certification or performance validation.

## 5. What would change the conclusion

The strongest next test is to freeze the feature definitions and predictor, then evaluate a second independently instrumented transformer across a warmer season and higher loads. Compare whole-period error with errors immediately after large current changes. Estimate uncertainty using contiguous time blocks and check sensitivity to block length. Reserve a further period for any recalibration. If access to independently confirmed events becomes available, define event windows and alarm persistence before scoring false alarms per asset-month, event recall and warning lead time. Until then, a large residual is a reason to investigate the forecast and data quality. Its physical cause remains unresolved.
