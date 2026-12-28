import numpy as np
import pandas as pd
import pytest
from sklearn.datasets import make_classification

from ordmodel import LABELS, OrdModelClassifier


@pytest.fixture
def sample_data():
    X, y = make_classification(
        n_samples=400,
        n_features=10,
        n_informative=7,
        n_redundant=1,
        n_classes=5,
        n_clusters_per_class=1,
        random_state=17,
    )
    return pd.DataFrame(X, columns=[f"feature_{i}" for i in range(X.shape[1])]), np.array(
        [LABELS[index] for index in y]
    )


def small_model():
    return OrdModelClassifier(
        model_params={"n_estimators": 25, "max_depth": 2},
        random_state=17,
        test_size=0.25,
    )


def test_fit_predict_and_probability_contract(sample_data):
    X, y = sample_data
    model = small_model().fit(X, y)

    result = model.predict_one(X.iloc[0].to_dict())

    assert result["prediction"] in LABELS
    assert list(result["probability"]) == list(LABELS)
    assert sum(result["probability"].values()) == pytest.approx(1.0)
    assert all(0.0 <= value <= 1.0 for value in result["probability"].values())


def test_evaluation_matrix_and_metrics_are_consistent(sample_data):
    X, y = sample_data
    report = small_model().fit_evaluate(X, y)

    matrix = np.asarray(report["confusion_matrix"])
    assert matrix.shape == (5, 5)
    assert matrix.sum() == report["n_test"]
    assert matrix.trace() / matrix.sum() == pytest.approx(report["metrics"]["accuracy"])


def test_save_and_load_round_trip(sample_data, tmp_path):
    X, y = sample_data
    model = small_model().fit(X, y)
    artifact = tmp_path / "ordmodel.joblib"
    model.save(artifact)

    loaded = OrdModelClassifier.load(artifact)

    assert loaded.predict(X.iloc[:5]).tolist() == model.predict(X.iloc[:5]).tolist()


def test_rejects_non_numeric_features(sample_data):
    X, y = sample_data
    X = X.copy()
    X["bad"] = "not numeric"

    with pytest.raises(TypeError):
        small_model().fit(X, y)


def test_rejects_unknown_labels(sample_data):
    X, y = sample_data
    y = y.copy()
    y[0] = "Z"

    with pytest.raises(ValueError, match="Unknown target labels"):
        small_model().fit(X, y)


def test_rejects_missing_features_at_prediction(sample_data):
    X, y = sample_data
    model = small_model().fit(X, y)

    with pytest.raises(ValueError, match="Feature mismatch"):
        model.predict(X.drop(columns=["feature_0"]))
