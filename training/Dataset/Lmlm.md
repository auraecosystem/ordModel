---
name: ordModel
description: Modernized GradientBoosting Ordinal Classification Model
version: 2.0.0
status: Experimental
author: Seriki Walter Yakub
---
## Model Configuration

```yaml
algorithm: GradientBoostingClassifier

scale: true
center: true

labels:
  - A
  - B
  - C
  - D
  - E

multilabel: false
population_rates: null

parameters:
  loss: log_loss
  learning_rate: 0.01
  n_estimators: 500
  criterion: friedman_mse
  max_depth: 5
  max_features: log2
  max_leaf_nodes: null
  min_samples_split: 2
  min_samples_leaf: 1
  min_weight_fraction_leaf: 0.0
  min_impurity_decrease: 0.0
  ccp_alpha: 0.0
  subsample: 1.0
  random_state: 42
  n_iter_no_change: null
  tol: 0.0001
  validation_fraction: 0.1
  verbose: 0
  warm_start: false

label_weights: null
```

## Environment

| Component | Original | Modernized target |
|---|---|---|
| RevScoring | 2.11.0 | Compatibility adapter required |
| Python | 3.7.3 | 3.11+ |
| Platform | Debian Linux | Modern Linux |
| Architecture | x86_64 | x86_64 |
| Implementation | CPython | CPython |
| Scikit-learn loss | deviance | log_loss |

**Removed obsolete parameters:**
- `min_impurity_split`
- `presort`

## Dataset Statistics

Total observations: **8,970**

| Label | Samples | Population rate |
|---|---:|---:|
| A | 895 | 10.0% |
| B | 786 | 8.8% |
| C | 2,295 | 25.6% |
| D | 1,992 | 22.2% |
| E | 3,002 | 33.5% |

## Original Confusion Matrix

Rows represent actual labels; columns represent predicted labels.

| Actual / Predicted | A | B | C | D | E |
|---|---:|---:|---:|---:|---:|
| A | 761 | 80 | 53 | 1 | 0 |
| B | 92 | 443 | 231 | 20 | 0 |
| C | 37 | 132 | 1,993 | 128 | 5 |
| D | 0 | 8 | 117 | 1,724 | 143 |
| E | 0 | 0 | 4 | 82 | 2,916 |

## Original Classification Metrics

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

**Important:** These are the original reported statistics, not newly measured results.

## Per-Class Performance

| Class | Recall | Precision | F1 | ROC-AUC |
|---|---:|---:|---:|---:|
| A | 0.850 | 0.855 | 0.853 | 0.981 |
| B | 0.564 | 0.668 | 0.611 | 0.951 |
| C | 0.868 | 0.831 | 0.849 | 0.967 |
| D | 0.865 | 0.882 | 0.874 | 0.972 |
| E | 0.971 | 0.952 | 0.961 | 0.989 |

## Modernization Priorities

1. Improve B/C classification boundaries.
2. Introduce deterministic training.
3. Validate class probabilities.
4. Add stratified cross-validation.
5. Add ordinal-aware evaluation.
6. Recompute confusion matrices and metrics from the same held-out predictions.
7. Introduce model versioning and reproducibility.
8. Preserve the original five-class prediction contract.

## Evaluation Integrity

The original confusion matrix has a diagonal sum of:

```text
761 + 443 + 1993 + 1724 + 2916 = 7837
```

Therefore, its implied accuracy is:

```text
7837 / 8970 = 0.8736
```

**Confusion matrix accuracy: 87.36%.**

The original report states 95.0% accuracy.

These figures are inconsistent and must be reconciled against the original evaluation data before certification.

## Prediction Schema

```json
{
  "prediction": "C",
  "probability": {
    "A": 0.02,
    "B": 0.08,
    "C": 0.75,
    "D": 0.12,
    "E": 0.03
  }
}
```

The prediction above is illustrative.

## Modern Evaluation Requirements

- Accuracy
- Balanced accuracy
- Precision
- Recall
- F1-score
- ROC-AUC
- PR-AUC
- Log loss
- Confusion matrix
- Matthews correlation coefficient
- Cohen's kappa
- Ordinal classification error

## Compatibility Notice

The updated configuration targets modern Scikit-learn. RevScoring 2.11.0 may require compatibility changes before accepting the updated model configuration.

The original dataset and trained model are required to reproduce the reported performance.

---

**ordModel — LMLM Machine Learning Component**

Author: Seriki Walter Yakub  
Version: 2.0.0  
Status: Experimental
