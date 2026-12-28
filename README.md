# ordModel

A reproducible five-class Gradient Boosting classifier for labels **A–E**.

> **Model semantics:** the current implementation is a nominal multiclass
> `GradientBoostingClassifier`. It predicts the ordered labels A–E, but the
> estimator does not itself enforce ordinal distances or monotonicity.

## Requirements

- Python 3.10+
- Dependencies declared in `pyproject.toml`

## Install

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

## Train from CSV

The CSV must contain numeric feature columns and one target column containing
A, B, C, D, or E.

```bash
ordmodel-train data.csv --target label --output artifacts/ordmodel.joblib
```

To select a YAML configuration:

```bash
ordmodel-train data.csv --target label --config config/model.yaml \
  --output artifacts/ordmodel.joblib
```

The command uses a stratified holdout split, a fixed random seed, and writes
both the fitted model and a JSON evaluation report beside the output file.

## Python API

```python
import pandas as pd
from ordmodel import OrdModelClassifier

frame = pd.read_csv("data.csv")
X = frame.drop(columns=["label"])
y = frame["label"]

model = OrdModelClassifier()
report = model.fit_evaluate(X, y)
print(report["metrics"])
model.save("artifacts/ordmodel.joblib")

loaded = OrdModelClassifier.load("artifacts/ordmodel.joblib")
print(loaded.predict_one(X.iloc[0].to_dict()))
```

## Evaluation integrity

The evaluation report includes a confusion matrix and accuracy computed from
the same holdout predictions. The historical report in [ordModel.md](ordModel.md)
is retained as historical evidence, not as a reproduced benchmark.

The supplied confusion matrix totals 8,970 observations and has 7,837 correct
predictions, yielding **87.36% accuracy**. This does not match the separately
reported 95.0% accuracy. Resolve the source evaluation/filtering discrepancy
before treating either value as the definitive model score.

## Development

```bash
pytest
```

See [config/model.yaml](config/model.yaml) for the default model configuration.
