# GridSense AI

[Live demo](https://grid.relixsx.com/) · [Sensor experiment](https://grid.relixsx.com/#benchmark) · [Technical report](https://grid.relixsx.com/GridSense_Report.pdf)
Six-hour transformer top-oil forecasts with a measured-data replay, uncertainty checks and a separate thermal lab. Project owner • [Lateef Oluwatobi Olatunji](https://relixsx.com/).

**Try it.** Select *Largest trend error* to inspect a 4.59 °C miss. Switch to *Heat balance* to test whether the error survives a change of model. Choose *Missing current* to make the predictor abstain. Use *Benchmarks* for the complete test segment.

![Forecast replay](docs/Replay.jpg)

## What the experiment found

September selected trend ridge. On 1,392 held-out November–December origins it delivered 0.707 °C MAE vs 0.722 °C for persistence. The paired 95% three-day block interval on the difference spans zero. Heat balance achieved 0.527 °C retrospectively. The model selected before testing stays the default. A nominal 90% band covered 85.6%. These results describe one lightly loaded asset in Norway. A miss provides no verified equipment diagnosis.

## Start locally

Use Python 3.11 or newer. From the root run `python3 passenger_wsgi.py` and open http://127.0.0.1:8000/. The production UI requires only the contents of dist on a static HTTP server. Browser inference uses no service token. The WSGI version also supplies an API. A local development server should remain on loopback.

## Reproduce on a CPU

Python 3.12 is the reference training environment. Apple Silicon can use the native arm64 interpreter. No CUDA, PyTorch, MLX, accounts or paid model APIs are necessary. Node is used for the cross-language check.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-training.txt
export OPENBLAS_NUM_THREADS=1
python train.py
python explore.py
python robustness.py
bash verify.sh
python -m pip install reportlab==4.4.9
python report.py
python package.py
```

The supplied data are pinned by SHA-256. Removing the local sensor file triggers acquisition from Zenodo on the next training run. Regeneration overwrites derived files. On a different CPU, compare numerical metrics within tolerance. Verify calculations before revising the editable manuscript. The report renderer uses fixed layouts and some manually rounded release results. The report and source download in dist can be regenerated using the last two steps. The source ZIP intentionally excludes its own copy.

## Evidence

| Resource | Contents |
|---|---|
| [Report](dist/GridSense_Report.pdf) · [Editable manuscript](docs/report.md) | Questions, derivation, charts, limitations and references |
| [Research comparison](docs/literature.md) · [Decisions](docs/decisions.md) | Prior evidence, industrial workflows and experiments |
| [Dataset card](data/README.md) · [Model cards](docs/models.md) | Rights, input conventions, configurations and failure modes |
| [Predictions](docs/forecasts.csv) · [Metrics](dist/results.json) · [Follow-up](dist/followup.json) | Recompute any reported error by origin |
| [Runtime and deployment](DEPLOY.md) · [Security](SECURITY.md) | cPanel steps, API contract and host assumptions |
| [Test log](docs/tests.txt) · [Contributions](CONTRIBUTIONS.md) | Verification evidence and AI assistance |

## System architecture

```mermaid
flowchart TD
 A[Measured CSV] --> B[Checksum and hourly grid]
 B --> C[Split then window]
 C --> D[Fit six approaches]
 D --> E[September selection]
 E --> F[October interval calibration]
 F --> G[November and December evaluation]
 G --> H[Benchmark tables]
 F --> I[Numeric model export]
 I --> J[Browser replay]
 I --> K[Passenger forecast API]
 C --> L[Test readings]
 L --> J
 M[Illustrative heat equation] --> N[Thermal lab]
```

Independent of AgentEval Nexus, GridAgent and EfficientAI Edge. The application never requests access to live equipment. Data credit to Bærug, Madshaven & Espedal, © 2025 SINTEF Energi AS, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [licensing](LICENSE).

## Revision 2 • sensor disagreement

In Benchmarks, vary a constant sensor offset and compare single and shared shifts. This exploratory study uses a fourth measured channel, bottom oil in °C. The original forecast API and default replay remain unchanged. Run robustness.py after training to reproduce delayed rolling intervals, stress trials and the separate gradient estimator. See docs/guard.csv for each origin. The browser uses precomputed auxiliary predictions, then calculates the offset response and substitution decision at each origin. No physical fault labels are inferred. The original screenshots document the first release.
