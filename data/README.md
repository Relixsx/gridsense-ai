# Dataset card • measured transformer data

Håvard Bærug, Inge Madshaven and Camilla Espedal (2025), *Supporting data for thermomechanical modelling of clamping force in power transformer in operation*, v1.0. [Data and README](https://doi.org/10.5281/zenodo.17223516) · [companion paper](https://doi.org/10.1109/TPWRD.2026.3706135). © 2025 SINTEF Energi AS, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No endorsement implied.

The unchanged Barug2025_sensordata.csv is renamed sensor.csv. Download the measured file only from Zenodo or run train.py to retrieve it if absent. Verify SHA-256 6aa7384867aace7b697b9e17778decbbdbde280db1fd7983faee08c259b19e51. The separate calculated file is excluded. Adaptations include selection of three channels, shortened timestamp display, chronological windows and predictions. Preserve this attribution, source, licence and change notice when redistributing readings.

A single 40 MVA ONAN transformer, southern Norway, 2024. Reported load typically around 10–30% of nominal. There are 8,592 unique, sorted, timezone-naive timestamps in a grid of 8,784 hours. Two gaps of 144 and 48 hours. No missing values on the three retained channels in observed rows. Voltage in kV, other temperatures and clamping measurements remain unused. The two hot-spot channels lack 3 values each. Force and pressure each lack 1,162. No asset transfer or ground-truth events are available.

| Channel | Minimum | Mean | Median | Maximum |
|---|---:|---:|---:|---:|
| Top oil °C | 3.83 | 23.38 | 23.20 | 38.86 |
| Ambient °C | −19.58 | 8.88 | 9.02 | 25.97 |
| Current A | 8.41 | 30.50 | 27.59 | 75.10 |

Target is the measured sensor value six hours later. Treat instrument uncertainty and hour aggregation as limitations. No corrected target, class label, confirmed fault, event prevalence, local Nigerian observation or maintenance history is inferred. Browser readings contain November and December only. Each row is [source hour, oil, ambient, current]. The Z suffix in the client is used only to do gap arithmetic without local daylight-saving conversion. It asserts no source timezone. Synthetic bias trials and the independent lab must stay separate from measured outcomes.
The exploratory robustness extension also uses measured bottom oil in °C to estimate the top-to-bottom gradient. dist/audit.json contains original top oil, estimated top oil, original heat forecast and target at each test origin, in that order.
