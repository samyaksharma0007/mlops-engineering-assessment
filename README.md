# ML/MLOps Engineering Assessment

## Requirements

- Python 3.11+
- Docker (optional)

## Install

```bash
pip install -r requirements.txt
```

## Run

```bash
python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log
```

## Docker

Build:

```bash
docker build -t mlops-task .
```

Run:

```bash
docker run --rm mlops-task
```

## Output

The program generates:

- metrics.json
- run.log

## Assumptions

- The CSV contains a `close` column.
- The rolling mean uses the configured window size.
- The first `window-1` rows produce `NaN` rolling mean values and are handled automatically by pandas.