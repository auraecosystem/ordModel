"""Training, inference, persistence, and evaluation for ordModel."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping, Sequence

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    log_loss,
    matthews_corrcoef,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

LABELS = ("A", "B", "C", "D", "E")
DEFAULT_PARAMS: dict[str, Any] = {
    "learning_rate": 0.01,
    "loss": "log_loss",
    "n_estimators": 500,
    "criterion": "friedman_mse",
    "min_samples_split": 2,
    "min_samples_leaf": 1,
    "min_weight_fraction_leaf": 0.0,
    "max_depth": 5,
    "min_impurity_decrease": 0.0,
    "init": None,
    "max_features": "log2",
    "max_leaf_nodes": None,
    "warm_start": False,
    "subsample": 1.0,
    "random_state": 42,
    "validation_fraction": 0.1,
    "n_iter_no_change": None,
    "tol": 0.0001,
    "ccp_alpha": 0.0,
    "verbose": 0,
}


def _validate_xy(X: Any, y: Any) -> tuple[pd.DataFrame, np.ndarray]:
    frame = pd.DataFrame(X).copy()
    target = np.asarray(y).reshape(-1)

    if frame.empty or frame.shape[1] == 0:
        raise ValueError("X must contain at least one feature column.")
    if len(frame) != len(target):
        raise ValueError("X and y must contain the same number of rows.")
    if len(target) < 10:
        raise ValueError("At least 10 observations are required for a stratified split.")
    if frame.columns.duplicated().any():
        raise ValueError("Feature column names must be unique.")
    if not all(pd.api.types.is_numeric_dtype(dtype) for dtype in frame.dtypes):
        raise TypeError("All feature columns must be numeric.")
    if not np.isfinite(frame.to_numpy(dtype=float)).all():
        raise ValueError("Features must not contain NaN or infinite values.")
    unknown = sorted(set(target.tolist()) - set(LABELS))
    if unknown:
        raise ValueError(f"Unknown target labels {unknown}; expected labels {list(LABELS)}.")

    counts = pd.Series(target).value_counts()
    if (counts < 2).any():
        raise ValueError("Every observed class needs at least two samples for stratification.")
    return frame, target


class OrdModelClassifier:
    """A deterministic, five-class Gradient Boosting classifier.

    StandardScaler is retained to represent the source configuration's
    scale/center intent. Tree boosting does not generally require scaling;
    the scaler is included for pipeline consistency, not because it is
    expected to improve tree splits.
    """

    def __init__(
        self,
        model_params: Mapping[str, Any] | None = None,
        labels: Sequence[str] = LABELS,
        random_state: int = 42,
        test_size: float = 0.2,
    ) -> None:
        self.labels = tuple(labels)
        if self.labels != LABELS:
            raise ValueError(f"labels must be exactly {list(LABELS)} in this version.")
        if not 0.05 <= test_size <= 0.5:
            raise ValueError("test_size must be between 0.05 and 0.5.")

        params = {**DEFAULT_PARAMS, **dict(model_params or {})}
        params["random_state"] = random_state
        self.random_state = random_state
        self.test_size = test_size
        self.model_params = params
        self.pipeline = Pipeline(
            [
                ("scale", StandardScaler()),
                ("classifier", GradientBoostingClassifier(**params)),
            ]
        )
        self.feature_names_: list[str] | None = None
        self.classes_: tuple[str, ...] | None = None

    def fit(self, X: Any, y: Any) -> "OrdModelClassifier":
        frame, target = _validate_xy(X, y)
        present = set(target.tolist())
        if present != set(self.labels):
            raise ValueError(
                f"Training data must contain all labels {list(self.labels)}; "
                f"found {sorted(present)}."
            )
        self.pipeline.fit(frame, target)
        self.feature_names_ = frame.columns.astype(str).tolist()
        self.classes_ = tuple(self.pipeline.named_steps["classifier"].classes_.tolist())
        return self

    def predict(self, X: Any) -> np.ndarray:
        self._require_fitted()
        frame = self._prepare_features(X)
        return self.pipeline.predict(frame)

    def predict_proba(self, X: Any) -> np.ndarray:
        self._require_fitted()
        frame = self._prepare_features(X)
        raw = self.pipeline.predict_proba(frame)
        estimator_classes = self.pipeline.named_steps["classifier"].classes_
        aligned = np.zeros((len(frame), len(self.labels)), dtype=float)
        for source_index, label in enumerate(estimator_classes):
            aligned[:, self.labels.index(str(label))] = raw[:, source_index]
        return aligned

    def predict_one(self, features: Mapping[str, float]) -> dict[str, Any]:
        frame = pd.DataFrame([dict(features)])
        probabilities = self.predict_proba(frame)[0]
        prediction = self.labels[int(np.argmax(probabilities))]
        return {
            "prediction": prediction,
            "probability": {
                label: float(probabilities[index])
                for index, label in enumerate(self.labels)
            },
        }

    def fit_evaluate(self, X: Any, y: Any) -> dict[str, Any]:
        frame, target = _validate_xy(X, y)
        if set(target.tolist()) != set(self.labels):
            raise ValueError(f"Evaluation requires all labels {list(self.labels)}.")
        X_train, X_test, y_train, y_test = train_test_split(
            frame,
            target,
            test_size=self.test_size,
            random_state=self.random_state,
            stratify=target,
        )
        self.fit(X_train, y_train)
        predictions = self.predict(X_test)
        probabilities = self.predict_proba(X_test)
        matrix = confusion_matrix(y_test, predictions, labels=list(self.labels))
        metrics = {
            "accuracy": float(accuracy_score(y_test, predictions)),
            "balanced_accuracy": float(balanced_accuracy_score(y_test, predictions)),
            "precision_macro": float(
                precision_score(y_test, predictions, labels=list(self.labels),
                                average="macro", zero_division=0)
            ),
            "recall_macro": float(
                recall_score(y_test, predictions, labels=list(self.labels),
                             average="macro", zero_division=0)
            ),
            "f1_macro": float(
                f1_score(y_test, predictions, labels=list(self.labels),
                         average="macro", zero_division=0)
            ),
            "matthews_corrcoef": float(matthews_corrcoef(y_test, predictions)),
            "log_loss": float(log_loss(y_test, probabilities, labels=list(self.labels))),
        }
        return {
            "model": "ordModel",
            "version": "2.1.0",
            "labels": list(self.labels),
            "random_state": self.random_state,
            "test_size": self.test_size,
            "n_train": int(len(y_train)),
            "n_test": int(len(y_test)),
            "metrics": metrics,
            "confusion_matrix": matrix.tolist(),
            "classification_report": classification_report(
                y_test, predictions, labels=list(self.labels), output_dict=True,
                zero_division=0,
            ),
        }

    def save(self, path: str | Path) -> None:
        self._require_fitted()
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(
            {
                "pipeline": self.pipeline,
                "labels": self.labels,
                "model_params": self.model_params,
                "random_state": self.random_state,
                "test_size": self.test_size,
                "feature_names": self.feature_names_,
                "version": "2.1.0",
            },
            destination,
        )

    @classmethod
    def load(cls, path: str | Path) -> "OrdModelClassifier":
        artifact = joblib.load(Path(path))
        instance = cls(
            model_params=artifact["model_params"],
            labels=artifact["labels"],
            random_state=artifact["random_state"],
            test_size=artifact["test_size"],
        )
        instance.pipeline = artifact["pipeline"]
        instance.feature_names_ = artifact["feature_names"]
        instance.classes_ = tuple(artifact["labels"])
        return instance

    def save_report(self, report: Mapping[str, Any], path: str | Path) -> None:
        destination = Path(path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    def _prepare_features(self, X: Any) -> pd.DataFrame:
        frame = pd.DataFrame(X).copy()
        expected = self.feature_names_
        if expected is None:
            raise RuntimeError("Model has not been fitted.")
        missing = [name for name in expected if name not in frame.columns]
        extra = [name for name in frame.columns if name not in expected]
        if missing or extra:
            raise ValueError(f"Feature mismatch; missing={missing}, unexpected={extra}.")
        frame = frame[expected]
        if not all(pd.api.types.is_numeric_dtype(dtype) for dtype in frame.dtypes):
            raise TypeError("All feature columns must be numeric.")
        if not np.isfinite(frame.to_numpy(dtype=float)).all():
            raise ValueError("Features must not contain NaN or infinite values.")
        return frame

    def _require_fitted(self) -> None:
        if self.feature_names_ is None:
            raise RuntimeError("Model has not been fitted.")
