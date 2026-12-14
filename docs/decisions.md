# Research decisions and experiment log

| Proposal | Evidence and alternatives | Decision and expected benefit | Limit and verification |
|---|---|---|---|
| Fault classifier from oil or SCADA data | DGA sources lacked sufficient traceable examples for an asset-independent thermal study. The Norwegian archive separates sensor and model outputs. | Predict top oil six hours ahead to provide a falsifiable forecast at a fixed review horizon. | No event labels. Hash, schema, counts and two gaps checked. Operational usefulness of six hours remains untested. |
| Apply nameplate equations or a PINN | No full equipment parameter set, phase convention or future weather. A thermal recurrence admits a bounded regression. | Fit constant + exchange + I² and test thermal features separately. | Bulk heat approximation ignores changing forcing. Compare with persistence, trend, raw and forest. |
| Use deep sequences | One seasonal cycle and 5,688 dependent training windows. RNNs, MLX or MPS add tuning and serving complexity. | Standard CPU training plus exact JSON export makes ablation and independent implementation feasible. | Deep learning superiority untested. No GPU or Apple benchmark. |
| Choose September MAE winner | Hold fit fixed through August, use September only for selection. Trend wins at 0.673. | Freeze trend even though heat ranks first in winter. | Trend lost to persistence in December. Compare months and calendar-block intervals. |
| Assume nominal 90% coverage | October fixed radius avoids fitting to test responses. | Report observed coverage, gate missing values and extrapolation. | 201 misses. A 2 °C input offset defeated the guard. Consider delayed online recalibration on new data. |
| Simulate cooling degradation | Lack of confirmed interventions prevents supervised claims. | Expose idealized exponential response under controlled forcing in a separate lab. | Test constant equilibrium and directional response. It cannot reconstruct the source asset. |
| Production inference in a heavy Python service | Prior AgentEval Nexus architecture provided a Python reference. Account-specific limits require cPanel sign-in. | Serve portable equations in the browser plus an optional stdlib Passenger API. | Cross-check every origin. No throughput or quota claim. |

## Follow-up after the primary holdout

The model ranking reversed. The script explore.py evaluated five expanding training periods through May–September, added an October interval to the already fitted heat comparator and compared its error with persistence using paired three-day bins. Heat never won those earlier folds. The winter improvement may be specific to that regime. These exploratory checks reused observed data. No fit, ranking rule, default or headline forecast was revised. The study inspected whole-year descriptive ranges before fitting and was not blinded or preregistered. Another untouched asset would be stronger evidence than further tuning here.

The source archive is suitable for reruns. A next experiment should record predeclared groups by change in measured current, seek independent weather forecasts available at the origin, and use additional years. Bring in a multi-asset holdout before considering deep residual learning or compression. Acquire genuinely confirmed inspection events before estimating event recall, alert lead time or warning burden.
