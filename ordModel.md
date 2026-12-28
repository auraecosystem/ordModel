---
name: ordModel
description: Reproducible five-class Gradient Boosting classifier
version: "2.1.0"
status: experimental

model:
  family: GradientBoostingClassifier
  labels: [A, B, C, D, E]
  multilabel: false
  target_order_is_ordinal: true
  estimator_is_ordinal: false
  preprocessing:
    scale: true
    center: true
  parameters:
    learning_rate: 0.01
    loss: log_loss
    max_depth: 5
    max_features: log2
    n_estimators: 500
    criterion: friedman_mse
    subsample: 1.0
    random_state: 42
    min_samples_leaf: 1
    min_samples_split: 2
    ccp_alpha: 0.0

environment:
  python: ">=3.10"
  implementation: CPython
  platform: Linux
  architecture: x86_64
  scikit_learn: ">=1.4,<2.0"

evaluation:
  stratified_holdout: true
  reproducible: true
  verify_confusion_matrix: true
  verify_metric_consistency: true
  metrics:
    - accuracy
    - balanced_accuracy
    - precision_macro
    - recall_macro
    - f1_macro
    - matthews_corrcoef
    - log_loss

score_schema:
  type: object
  required: [prediction, probability]
  properties:
    prediction:
      type: string
      enum: [A, B, C, D, E]
    probability:
      type: object
      required: [A, B, C, D, E]
      properties:
        A: { type: number, minimum: 0, maximum: 1 }
        B: { type: number, minimum: 0, maximum: 1 }
        C: { type: number, minimum: 0, maximum: 1 }
        D: { type: number, minimum: 0, maximum: 1 }
        E: { type: number, minimum: 0, maximum: 1 }
---

# ordModel — Model Specification and Historical Evaluation

## Model implementation

The executable implementation is in `src/ordmodel/`. It provides training,
stratified holdout evaluation, prediction probabilities, model persistence,
and a command-line entry point. See [README.md](README.md) for installation
and usage, and [config/model.yaml](config/model.yaml) for the configuration.

The estimator is a nominal five-class `GradientBoostingClassifier`. Labels
A–E have an intended order, but the estimator does not model ordinal distances.
A genuinely ordinal estimator would be a separate model-family change and
should be benchmarked against this baseline.

## Dataset statistics from the supplied historical report

Total observations: **8,970**

| Label | Count | Sample rate |
|---|---:|---:|
| A | 895 | 10.0% |
| B | 786 | 8.8% |
| C | 2,295 | 25.6% |
| D | 1,992 | 22.2% |
| E | 3,002 | 33.5% |

## Historical confusion matrix

| Actual / Predicted | A | B | C | D | E |
|---|---:|---:|---:|---:|---:|
| A | 761 | 80 | 53 | 1 | 0 |
| B | 92 | 443 | 231 | 20 | 0 |
| C | 37 | 132 | 1,993 | 128 | 5 |
| D | 0 | 8 | 117 | 1,724 | 143 |
| E | 0 | 0 | 4 | 82 | 2,916 |

## Historical reported metrics

| Metric | Micro | Macro |
|---|---:|---:|
| Match rate | 0.247 | 0.200 |
| Filter rate | 0.753 | 0.800 |
| Recall | 0.874 | 0.824 |
| !Recall | 0.965 | 0.968 |
| Precision | 0.871 | 0.838 |
| !Precision | 0.970 | 0.969 |
| F1 | 0.872 | 0.830 |
| !F1 | 0.967 | 0.968 |
| Accuracy | 0.950 | 0.949 |
| FPR | 0.035 | 0.032 |
| ROC-AUC | 0.976 | 0.972 |
| PR-AUC | 0.919 | 0.884 |

These values are preserved from the supplied report and have not been independently
reproduced by the new implementation. The semantics of the original `!` metrics
were not available in the supplied material and are therefore left unchanged.

## Historical per-class performance

| Class | Recall | Precision | F1 | ROC-AUC |
|---|---:|---:|---:|---:|
| A | 0.850 | 0.855 | 0.853 | 0.981 |
| B | 0.564 | 0.668 | 0.611 | 0.951 |
| C | 0.868 | 0.831 | 0.849 | 0.967 |
| D | 0.865 | 0.882 | 0.874 | 0.972 |
| E | 0.971 | 0.952 | 0.961 | 0.989 |

Class B remains the weakest class in the historical report and is a priority
for further error analysis.

## Evaluation integrity warning

The confusion matrix diagonal is:

```text
761 + 443 + 1993 + 1724 + 2916 = 7837
```

Recomputed accuracy:

```text
7837 / 8970 = 0.8736
```

The confusion matrix therefore implies **87.36% accuracy**, not the separately
reported **95.0%**. The two figures may refer to different filtering or
evaluation stages. Neither should be silently substituted for the other.
The new evaluator computes its confusion matrix and accuracy from the same
holdout predictions, and includes a test that checks their consistency.

## Removed obsolete parameters

The old `min_impurity_split` and `presort` parameters are not used. They are
not accepted by current scikit-learn Gradient Boosting estimators.

## Reproducibility and validation

- Fixed random seed by default (`42`).
- Stratified train/test split.
- Fixed label order in confusion matrices and probability output.
- Input validation for numeric, finite feature values.
- Probability output aligned to A–E.
- Unit tests for prediction contract, metric consistency, persistence, and
  invalid inputs.

## Compatibility

The old report identified RevScoring 2.11.0 and Python 3.7.3. The new package
is a standalone scikit-learn implementation targeting Python 3.10+ and
scikit-learn 1.4–1.x. It is **not claimed to be drop-in compatible with
RevScoring 2.11.0**. Integration with RevScoring requires a separately tested
adapter.
 
---

**ordModel | LMLM**

Author: Seriki Walter Yakub  
Version: 2.1.0  
Classification: Experimental  
Model family: Gradient Boosting  
Output: Five-class classification with probability scores
