# AeroHealth
Aircraft engine predictive maintenance and reliability analytics — educational prototype.

## Quick start (Windows PowerShell)
Extract the ZIP, open the AeroHealth folder in VS Code, and run `dir` to confirm app.py and requirements.txt are visible.

```powershell
python -m pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000. Model training occurs at startup; allow a short wait. Stop with Ctrl+C. If port 5000 is occupied, change the port in app.py.

## Data
The default demo generates 80 synthetic engine trajectories with a fixed random seed. It is NOT NASA data. 60 engines train the model and 20 unseen engines are truncated for evaluation. Sensor values are artificial and have no physical units.

To use NASA C-MAPSS FD001, download the original archive from https://www.nasa.gov/intelligent-systems-division/discovery-and-systems-health/pcoe/pcoe-data-set-repository/ (Turbofan Engine Degradation Simulation Data Set). Extract train_FD001.txt, test_FD001.txt and RUL_FD001.txt into data/ and restart. The model trains on the official training set and evaluates final observations of official test engines. Do not mix subsets. NASA data is simulated, not operational telemetry. Original data was not available in the creation environment; this import path has not been verified against the actual archive.

## Method
- RUL target: final training cycle minus current cycle. Uncapped target.
- Features: cycle and trailing five-observation means of 14 selected sensor channels. No future readings used.
- Random forest regression predicts remaining cycles. Median training-row RUL is the baseline.
- Isolation forest fitted to early-cycle training observations flags novelty, not diagnosed failures.
- Life index = min(100, max(0, predicted RUL / 125 × 100)). This is a heuristic, not physical health.
- High (≤30 cycles), Watch (≤60), Routine (>60) are demonstration review bands only.
- Cost simulator compares user-supplied event counts, costs and downtime; it does not forecast actual savings.

## Measured demo results
60 training engines, 20 unseen test engines: MAE 12.93 cycles, RMSE 17.58 cycles, R² 0.857, baseline MAE 40.25 cycles (creation environment). Results may vary with library versions. These are synthetic-demo results, not NASA benchmark performance.

## Files
app.py: Flask routes and CSV export. engine.py: data generation/import, feature engineering, training and evaluation. templates/index.html: dashboard. static/: CSS and JS. test_engine.py: analytics smoke test. INTERVIEW.md: preparation notes.

Run `python -m unittest test_engine` to test the analytics engine. Flask was unavailable in the creation environment; browser and HTTP integration were not tested there. No external JS or paid API is needed. No database or login is required. Data is held in memory.

## Limitations
Not certified for aviation, airworthiness, or actual maintenance decisions. No live aircraft data, component-specific failure diagnosis, calibrated uncertainty, maintenance logs, or real cost records. FD001 support is limited to engine degradation. CSV export only. Local application; public deployment is not included.
