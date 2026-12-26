"""Command-line training entry point."""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
import yaml

from .model import DEFAULT_PARAMS, OrdModelClassifier


def main() -> None:
    parser = argparse.ArgumentParser(description="Train and evaluate ordModel from a CSV file.")
    parser.add_argument("csv", help="Input CSV containing numeric features and target.")
    parser.add_argument("--target", required=True, help="Target column name.")
    parser.add_argument("--output", default="artifacts/ordmodel.joblib", help="Model artifact path.")
    parser.add_argument("--config", default="config/model.yaml", help="YAML model configuration.")
    args = parser.parse_args()

    data = pd.read_csv(args.csv)
    if args.target not in data.columns:
        parser.error(f"Target column {args.target!r} was not found in the CSV.")

    config_path = Path(args.config)
    config = yaml.safe_load(config_path.read_text(encoding="utf-8")) if config_path.exists() else {}
    params = {**DEFAULT_PARAMS, **config.get("model", {})}
    random_state = int(config.get("random_state", 42))
    test_size = float(config.get("test_size", 0.2))

    model = OrdModelClassifier(
        model_params=params,
        random_state=random_state,
        test_size=test_size,
    )
    report = model.fit_evaluate(data.drop(columns=[args.target]), data[args.target])
    model.save(args.output)
    report_path = Path(args.output).with_suffix(".metrics.json")
    model.save_report(report, report_path)
    print(f"Saved model: {args.output}")
    print(f"Saved evaluation: {report_path}")
    print(report["metrics"])


if __name__ == "__main__":
    main()
