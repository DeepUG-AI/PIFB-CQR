<table align="center"><tr><td align="center"><a href="showcase/concrete-robot.png"><img src="showcase/concrete-robot.png" width="82" alt="Concrete robot"></a></td><td align="center"><h1><img src="lettering/wordmark.png" width="296" alt="PIFB-CQR"></h1></td></tr></table>

<p align="center"><a href="https://github.com/DeepUG-AI/PIFB-CQR#readme">🌐 English</a> | <a href="README_CN.md">🌐 中文</a></p>

<p align="center"><strong>Predicting ultra-high-performance concrete compressive strength and quantifying prediction uncertainty.</strong></p>

<p align="center"><img src="showcase/badges-en.png" width="631" alt="UHPC · 28-day strength · Expert fusion"></p>

<p align="center"><a href="reel/fusion-en.gif"><img src="reel/fusion-en.gif" width="100%" alt="Three expert estimates combine to predict 140.84 MPa"></a></p>

<p><img src="plates/note-robot.png" width="21" alt=""> Three views of the same mixture yield 140.22, 141.14 and 140.72 MPa. Applying the frozen fusion weights gives <strong>140.84 MPa</strong>. The <a href="example.csv">example input</a> contains the mixture shown here.</p>

## <img src="showcase/section-robot.png" width="32" alt=""> <img src="lettering/en-1.png" width="651" alt="Why mixtures with similar recipes can differ in strength">

<p align="center"><a href="showcase/Fig01.png"><picture><source media="(prefers-reduced-motion: reduce)" srcset="showcase/Fig01.png"><img src="focus/engineering.webp" width="96%" alt="Engineering context for UHPC strength prediction."></picture></a><br><img src="plates/specimens.png" width="29" alt=""> <em>Engineering context for UHPC strength prediction.</em></p>

<p><img src="plates/note-robot.png" width="21" alt=""> An engineer choosing a trial mixture must weigh changes in binder composition, fibre dosage and curing conditions before casting a specimen. PIFB-CQR estimates 28-day compressive strength and the uncertainty around that estimate to help prioritise mixtures for testing.</p>

<p align="center"><a href="showcase/Fig02.png"><img src="plates/fig02.webp" width="96%" alt="Distributions of the mixture, test and strength variables."></a><br><img src="plates/specimens.png" width="29" alt=""> <em>Distributions of the mixture, test and strength variables.</em></p>

<p><img src="plates/note-robot.png" width="21" alt=""> The compiled literature data supply 24 inputs per record. Of 1,360 records, 952 were used for model development and 408 for historical evaluation. Removing 51 historical records whose inputs exactly matched development records leaves the 357-record subset used below.</p>

## <img src="showcase/section-robot.png" width="32" alt=""> <img src="lettering/en-2.png" width="545" alt="How the model learns from repeated mixtures">

<p align="center"><a href="showcase/Fig04.png"><picture><source media="(prefers-reduced-motion: reduce)" srcset="showcase/Fig04.png"><img src="plates/flow.webp" width="78%" alt="Expert fusion and prediction-conditioned residual calibration."></picture></a><br><img src="plates/specimens.png" width="29" alt=""> <em>Expert fusion and prediction-conditioned residual calibration.</em></p>

<p><img src="plates/note-robot.png" width="21" alt=""> The physics-informed TabPFN branch combines engineering descriptors with partial pooling of replicate strengths. Two complementary experts retain the original targets. After fusion, out-of-fold errors are used to estimate and calibrate a radius around each point prediction.</p>

## <img src="showcase/section-robot.png" width="32" alt=""> <img src="lettering/en-3.png" width="507" alt="Accuracy and uncertainty under evaluation">

<p align="center"><a href="showcase/Fig06.png"><picture><source media="(prefers-reduced-motion: reduce)" srcset="showcase/Fig06.png"><img src="focus/fit.webp" width="96%" alt="Measured and predicted strengths across three evaluation sets."></picture></a><br><img src="plates/specimens.png" width="29" alt=""> <em>Measured and predicted strengths across three evaluation sets.</em></p>

<p><img src="plates/note-robot.png" width="21" alt=""> Against SAGE-PB, the strongest comparator in the predefined 27-system benchmark, PIFB-Full reduced canonical RMSE by <strong>4.46%</strong> on training out-of-fold predictions, <strong>5.95%</strong> on all 408 historical records and <strong>5.21%</strong> on the 357-record subset. Removing the entire physics-informed branch increased mean repeated RMSE by 1.38%, 2.16% and 2.56%, respectively.</p>

With the point predictions held fixed, adaptive radii reduced the mean interval score by **8.77% at 90%** and **7.54% at 95%** over 30 repeated internal evaluations. Empirical coverage was 90.18% and 95.20%. On the 357-record historical subset, coverage of the nominal 90% interval was 88.24% with adaptive radii and 89.92% with fixed radii.

<p align="center"><a href="focus/shap.png"><picture><source media="(prefers-reduced-motion: reduce)" srcset="focus/shap.png"><img src="focus/shap.webp" width="96%" alt="Global feature contributions to the fitted strength predictor."></picture></a><br><img src="plates/specimens.png" width="29" alt=""> <em>Global feature contributions to the fitted strength predictor.</em></p>

<p><img src="plates/note-robot.png" width="21" alt=""> Curing temperature and fibre dosage have the largest mean absolute SHAP values in the explained sample. The distribution alongside the ranking shows how much each variable moves individual predictions and in which direction.</p>

## <img src="showcase/section-robot.png" width="32" alt=""> <img src="lettering/en-4.png" width="596" alt="From strength prediction to trial-mixture selection">

PIFB-CQR estimates strength and its uncertainty. The offline research platform uses the point predictor for individual mixtures, batch diagnostics, local explanations and constrained mixture searches. The reels follow a mixture through these uses.

<table><tr><th width="33%">Prediction & validation</th><th width="33%">Uncertainty & interpretation</th><th width="33%">Screening & material impacts</th></tr><tr><td><a href="reel/strength-en.gif"><img src="reel/strength-en.gif" width="100%" alt="Strength test specimen and historical observed-versus-predicted values"></a></td><td><a href="reel/uncertainty-en.gif"><img src="reel/uncertainty-en.gif" width="100%" alt="Matched calibration intervals and global SHAP contributions"></a></td><td><a href="reel/design-en.gif"><img src="reel/design-en.gif" width="100%" alt="Target mixtures and feasible cost–carbon trade-offs"></a></td></tr><tr><td valign="top">Single-mixture estimates; batch checks against measured strengths.</td><td valign="top">Calibrated research intervals; global SHAP and query-level SHAP/LIME.</td><td valign="top">Target strength, feasible trials and cost–carbon Pareto selection.</td></tr></table>

<p align="center"><a href="showcase/Fig16.png"><picture><source media="(prefers-reduced-motion: reduce)" srcset="showcase/Fig16.png"><img src="demonstration/platform-actions.webp" width="96%" alt="Offline platform for strength assessment and trial-mixture screening."></picture></a><br><img src="plates/specimens.png" width="29" alt=""> <em>Offline platform for strength assessment and trial-mixture screening.</em></p>

<p><img src="plates/note-robot.png" width="21" alt=""> The interface illustrates a separate 140.30 MPa query and a 20-record batch. It reports expert estimates and fixed-radius reference bounds, checks batch agreement using residuals and a Taylor diagram, and explains individual predictions with grouped SHAP and LIME. The adaptive intervals above belong to the research evaluation.</p>

In the recorded **140 ± 5 MPa** screening example, 45 of 48 candidates met the constraints and two were Pareto-efficient for material cost and embodied carbon. The platform balances absolute volume, screens mixture bounds and training support, then sums each constituent’s dosage times its unit price or production emission factor. Factor sensitivity and result exports support trial selection.

## <img src="showcase/section-robot.png" width="32" alt=""> <img src="lettering/en-5.png" width="63" alt="Data">

[Download the complete dataset (Excel, 1,754 records)](https://github.com/DeepUG-AI/PIFB-CQR/raw/refs/heads/main/UHPC_data.xlsx)

| Use | Records | Source |
|---|---:|---|
| Model development and out-of-fold evaluation | 952 | Published studies cited in the last column of the workbook |
| Historical evaluation | 408 | Published studies cited in the last column of the workbook |
| Strength assessment with the frozen predictor | 394 | Experimental data supplied by the research team |

The 1,360 literature records cover 131 publications. Dataset preparation drew on the [UHPC compilation by Malik et al., V2](https://doi.org/10.17632/czb7ww5pkz.2). We used the team's 394 experimental records for an exploratory evaluation of the frozen predictor.

## <img src="showcase/section-robot.png" width="32" alt=""> <img src="lettering/en-6.png" width="376" alt="Reproduce the historical results">

With Python 3.11 in a virtual environment, run:

```bash
python -m pip install numpy==2.4.6 pandas==2.3.3 openpyxl==3.1.5 scikit-learn==1.6.1
python reproduce.py
```

This command uses the archived out-of-fold and historical centers, refits the quantile models, checks both bounds for each record against the archived intervals, and calculates coverage, width and interval score. For the 394 records it recalculates the frozen predictor’s RMSE and MAE from the fused predictions. The [four-model comparison](assessment_metrics.csv) lists aggregate results for the fusion and its three experts. The historical canonical RMSE is 11.4018 MPa for the 408 records and 11.4926 MPa for the 357-record subset. The additional assessment yields 8.4788 MPa for the frozen point predictor.

## <img src="showcase/section-robot.png" width="32" alt=""> <img src="lettering/en-7.png" width="315" alt="Point-model release scope">

During peer review, this release provides the feature transformations, expert definitions, fusion and calibration algorithms, study data and archived predictions. The fitted SAGE coefficients, fusion coefficients and TabPFN/TabICL checkpoints are omitted from the current source release. Prediction of new mixtures with the study configuration requires those assets. The historical evaluation above runs with the public files.

## <img src="showcase/section-robot.png" width="32" alt=""> <img src="lettering/en-8.png" width="313" alt="Implementation and reuse">

- [features.py](features.py) implements the physics view and replicate-label shrinkage.
- [base_models.py](base_models.py) defines the experts and [point_model.py](point_model.py) implements their combination. [settings.json](settings.json) records the historical interval settings.
- [intervals.py](intervals.py) implements conditional quantile estimation and fold-wise calibration.
- [historical_intervals.csv](historical_intervals.csv) and [assessment_predictions.csv](assessment_predictions.csv) contain record-level outputs.

The MIT license covers the repository’s Python code. The upstream data attribution and model checkpoint terms apply separately.
