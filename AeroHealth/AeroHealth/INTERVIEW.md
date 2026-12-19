# Interview preparation
**What problem does AeroHealth solve?** It demonstrates how historical engine sensor readings can be used to estimate remaining useful life and visualize degradation patterns.

**Why Random Forest?** It combines decision trees to capture nonlinear relationships. It is a practical baseline for tabular sensor features. It cannot guarantee accurate predictions on unfamiliar operating conditions.

**How did you prevent leakage?** I split by engine, not random rows, and use trailing rolling averages. The model does not receive the engine's final cycle as an input.

**What is RUL?** Remaining useful life is the estimated number of cycles before the simulated end of life.

**What are MAE and RMSE?** MAE is average absolute error in cycles; RMSE penalizes large errors more. R² compares squared error with a mean-target reference.

**What is Isolation Forest?** It identifies observations that are easier to isolate in random trees. Here it detects deviations from early-cycle sensor patterns, not confirmed failures.

**Is this real aviation data?** The included demonstration is synthetic. The application supports NASA C-MAPSS FD001 simulated benchmark files, but NASA benchmark results must be measured after importing them.

**Resume bullet (after reviewing and running the project):** Developed a Python-based aircraft engine analytics prototype integrating rolling sensor features, Random Forest RUL estimation, Isolation Forest novelty detection, engine-level evaluation and interactive maintenance scenario visualization.

**GitHub description:** Aircraft engine predictive maintenance analytics with RUL estimation, sensor trends, anomaly detection and maintenance cost simulation using Python and Flask.
