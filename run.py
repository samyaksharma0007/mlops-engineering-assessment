import argparse
import json
import logging
import sys
import time

import numpy as np
import pandas as pd
import yaml


def setup_logger(log_file: str) -> None:
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
    )


def parse_arguments():
    parser = argparse.ArgumentParser()

    parser.add_argument("--input", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--log-file", required=True)

    return parser.parse_args()


def load_config(config_path: str) -> dict:
    with open(config_path, "r") as file:
        config = yaml.safe_load(file)

    required_keys = ["seed", "window", "version"]

    for key in required_keys:
        if key not in config:
            raise ValueError(f"Missing config key: {key}")

    np.random.seed(config["seed"])

    return config

def load_dataset(csv_path: str) -> pd.DataFrame:
    """
    Load the input CSV file, clean quoted rows,
    validate required columns and return a DataFrame.
    """
    try:
        # Read raw lines
        with open(csv_path, "r") as f:
            lines = [line.strip().strip('"') for line in f]

        from io import StringIO

        # Convert cleaned text into a DataFrame
        df = pd.read_csv(StringIO("\n".join(lines)))

        if df.empty:
            raise ValueError("Dataset is empty.")

        if "close" not in df.columns:
            raise ValueError("Missing required column: close")

        return df

    except FileNotFoundError:
        raise FileNotFoundError(f"Input file not found: {csv_path}")

    except Exception as e:
        raise ValueError(f"Failed to load dataset: {e}")
    
def process_data(df: pd.DataFrame, window: int):
    df["rolling_mean"] = df["close"].rolling(window=window).mean()

    df["signal"] = np.where(
        df["close"] > df["rolling_mean"],
        1,
        0
    )

    signal_rate = df["signal"].mean()

    return df, signal_rate

def write_metrics(output_path: str, metrics: dict) -> None:
    with open(output_path, "w") as file:
        json.dump(metrics, file, indent=4)
        

def main():
    args = parse_arguments()

    setup_logger(args.log_file)

    start_time = time.time()
    
    try:
        logging.info("Loading configuration...")
        config = load_config(args.config)
        logging.info("Configuration loaded successfully.")

        logging.info("Loading dataset...")
        df = load_dataset(args.input)
        logging.info(f"Dataset loaded. Rows: {len(df)}")

        logging.info("Computing rolling mean...")
        df, signal_rate = process_data(df, config["window"])
  
        logging.info("Generating trading signals...")

        latency_ms = int((time.time() - start_time) * 1000)

        metrics = {
        "version": config["version"],
        "rows_processed": len(df),
        "metric": "signal_rate",
        "value": round(float(signal_rate), 4),
        "latency_ms": latency_ms,
        "seed": config["seed"],
        "status": "success"
    }

        logging.info("Writing metrics...")
        write_metrics(args.output, metrics)

        logging.info("Execution completed successfully.")
        logging.info(metrics)

        print(json.dumps(metrics, indent=4))
    except Exception as e:

        latency_ms = int((time.time() - start_time) * 1000)

        metrics = {
            "version": "v1",
            "status": "error",
            "error_message": str(e)
        }

        write_metrics(args.output, metrics)

        logging.exception("Program failed.")

        print(json.dumps(metrics, indent=4))

        sys.exit(1)


if __name__ == "__main__":
    main()