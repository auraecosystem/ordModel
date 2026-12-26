---
name: ordModel
description: Modernized GradientBoosting ordinal classification model
version: "2.0.0"
status: experimental

site:
  type: static
  parameters:
    scale: true
    center: true
    labels: [A, B, C, D, E]
    multilabel: false
    population_rates: null
    ccp_alpha: 0.0
    criterion: friedman_mse
    init: null
    learning_rate: 0.01
    loss: log_loss
    max_depth: 5
    max_features: log2
    max_leaf_nodes: null
    min_impurity_decrease: 0.0
    min_samples_leaf: 1
    min_samples_split: 2
    min_weight_fraction_leaf: 0.0
    n_estimators: 500
    n_iter_no_change: null
    random_state: 42
    subsample: 1.0
    tol: 0.0001
    validation_fraction: 0.1
    verbose: 0
    warm_start: false
    label_weights: null

environment:
  revscoring_version: "2.11.0"
  python_version: "3.11+"
  python_implementation: CPython
  platform: Linux
  architecture: x86_64
  sklearn_loss: log_loss

evaluation:
  labels: [A, B, C, D, E]
  average: [micro, macro]
  metrics:
    - accuracy
    - precision
    - recall
    - f1
    - roc_auc
    - pr_auc
    - log_loss
    - confusion_matrix
    - balanced_accuracy
    - matthews_corrcoef
    - cohen_kappa

  validation:
    stratified: true
    reproducible: true
    independent_test_set: true
    verify_confusion_matrix: true
    probability_validation: true
    verify_metric_consistency: true

score_schema:
  title: Scikit-learn-based classifier score with probability
  type: object
  required:
    - prediction
    - probability
  properties:
    prediction:
      type: string
      enum: [A, B, C, D, E]
      description: Most likely predicted label

    probability:
      type: object
      required: [A, B, C, D, E]
      properties:
        A:
          type: number
          minimum: 0
          maximum: 1
        B:
          type: number
          minimum: 0
          maximum: 1
        C:
          type: number
          minimum: 0
          maximum: 1
        D:
          type: number
          minimum: 0
          maximum: 1
        E:
          type: number
          minimum: 0
          maximum: 1

---

# ordModel — Evaluation Report

## Dataset Statistics

Total observations: 8,970

| Label | Count | Sample rate |
|---|---:|---:|
| A | 895 | 10.0% |
| B | 786 | 8.8% |
| C | 2,295 | 25.6% |
| D | 1,992 | 22.2% |
| E | 3,002 | 33.5% |

## Confusion Matrix

| Actual / Predicted | A | B | C | D | E |
|---|---:|---:|---:|---:|---:|
| A | 761 | 80 | 53 | 1 | 0 |
| B | 92 | 443 | 231 | 20 | 0 |
| C | 37 | 132 | 1,993 | 128 | 5 |
| D | 0 | 8 | 117 | 1,724 | 143 |
| E | 0 | 0 | 4 | 82 | 2,916 |

## Historical Reported Metrics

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

These values are preserved from the supplied report and have not been independently reproduced.

## Per-Class Classification Performance

| Class | Recall | Precision | F1 | ROC-AUC |
|---|---:|---:|---:|---:|
| A | 0.850 | 0.855 | 0.853 | 0.981 |
| B | 0.564 | 0.668 | 0.611 | 0.951 |
| C | 0.868 | 0.831 | 0.849 | 0.967 |
| D | 0.865 | 0.882 | 0.874 | 0.972 |
| E | 0.971 | 0.952 | 0.961 | 0.989 |

## Evaluation Integrity

Confusion matrix diagonal:

```text
761 + 443 + 1993 + 1724 + 2916 = 7837
```

Recomputed accuracy:

```text
7837 / 8970 = 0.8736
```

Confusion matrix accuracy: **87.36%**

Originally reported accuracy: **95.0%**

Status: REQUIRES VERIFICATION.

The original metrics may have been generated using a different evaluation or filtering stage.

## Model Improvement Objectives

1. Improve class B recall and precision.
2. Reduce B/C classification confusion.
3. Preserve ordinal relationships between labels.
4. Validate probability calibration.
5. Introduce reproducible training.
6. Add stratified cross-validation.
7. Verify all evaluation metrics against the same prediction set.
8. Track model versions and training metadata.

## Prediction Contract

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

Probabilities must sum to approximately 1.0.

## Compatibility

The configuration uses modern Scikit-learn terminology.

RevScoring 2.11.0 compatibility must be tested separately. Updating the Python version alone does not guarantee compatibility.

---

**ordModel | LMLM**

Author: Seriki Walter Yakub  
Version: 2.0.0  
Classification: Experimental  
Model family: Gradient Boosting  
Output: Five-class ordinal classification
