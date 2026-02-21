# MLOps Engineering Internship: Technical Assessment

A miniature MLOps pipeline demonstrating reproducibility, deployment, logging, and structured metrics output for cryptocurrency signal generation.

## Overview

This project implements a batch processing pipeline that:
- Loads cryptocurrency OHLCV data from CSV
- Calculates rolling mean on closing prices
- Generates trading signals based on price vs rolling mean comparison
- Outputs structured metrics in JSON format
- Provides comprehensive logging
- Runs in a Docker container for reproducible deployment

## Project Structure

```
.
├── run.py              # Main Python script
├── config.yaml         # Configuration file
├── data.csv            # Input dataset (10,000 rows of OHLCV data)
├── requirements.txt    # Python dependencies
├── Dockerfile          # Container definition
├── README.md           # This file
├── TECHNICAL.md        # Technical documentation
├── metrics.json        # Example output (generated after run)
└── run.log             # Example log file (generated after run)
```

## Setup Instructions

### Prerequisites
- Python 3.9 or higher
- Docker (for containerized execution)

### Install Dependencies

```bash
pip install -r requirements.txt
```

## Local Execution Instructions

Run the pipeline locally with:

```bash
python run.py --input data.csv --config config.yaml \
  --output metrics.json --log-file run.log
```

### Command-Line Arguments

- `--input`: Path to input CSV file (required)
- `--config`: Path to YAML configuration file (required)
- `--output`: Path to output JSON metrics file (required)
- `--log-file`: Path to log file (required)

## Docker Instructions

### Build the Docker Image

```bash
docker build -t mlops-task .
```

### Run the Container

```bash
docker run --rm mlops-task
```

The container will:
1. Execute the pipeline automatically
2. Generate `metrics.json` and `run.log` inside the container
3. Print final metrics to stdout
4. Exit with code 0 on success, non-zero on failure

## Expected Output

### metrics.json Structure

```json
{
  "version": "v1",
  "rows_processed": 10000,
  "metric": "signal_rate",
  "value": 0.4990,
  "latency_ms": 127,
  "seed": 42,
  "status": "success"
}
```

### Error Output Format

```json
{
  "version": "v1",
  "status": "error",
  "error_message": "Description of what went wrong"
}
```

## Configuration

The `config.yaml` file contains:

```yaml
seed: 42          # Random seed for reproducibility
window: 5         # Rolling window size for mean calculation
version: "v1"     # Pipeline version identifier
```

## Dependencies

- **pandas** (2.0.3): Data manipulation and CSV processing
- **numpy** (1.24.3): Numerical computations and random seed
- **pyyaml** (6.0.1): YAML configuration file parsing

## Dataset Information

The `data.csv` file contains 10,000 rows of cryptocurrency OHLCV data:

| Column | Description | Usage |
|--------|-------------|-------|
| timestamp | Date and time of each data point | Reference |
| open | Opening price (USD) | Reference |
| high | Highest price in period (USD) | Reference |
| low | Lowest price in period (USD) | Reference |
| close | Closing price (USD) | **REQUIRED FOR CALCULATIONS** |
| volume_btc | Trading volume in BTC | Reference |
| volume_usd | Trading volume in USD | Reference |

## Pipeline Logic

1. **Configuration Loading**: Read config.yaml and set random seed
2. **Data Ingestion**: Load and validate CSV file
3. **Rolling Mean Calculation**: Compute rolling mean on close prices
4. **Signal Generation**: Compare close price to rolling mean (1 if close > rolling_mean, else 0)
5. **Metrics Calculation**: Compute signal_rate and execution time
6. **Output Generation**: Write JSON metrics and logs

## Error Handling

The pipeline gracefully handles:
- Missing input files
- Invalid CSV format
- Empty input files
- Missing required columns
- Invalid configuration structure

## Logging

Logs include:
- Job start/completion timestamps
- Configuration verification
- Data ingestion details
- Processing steps
- Metrics summary
- Error reporting

Example log output:
```
2024-01-06 16:00:00 - INFO - Job started
2024-01-06 16:00:00 - INFO - Config loaded: seed=42, window=5, version=v1
2024-01-06 16:00:00 - INFO - Data loaded: 10000 rows
2024-01-06 16:00:01 - INFO - Rolling mean calculated with window=5
2024-01-06 16:00:01 - INFO - Signals generated
2024-01-06 16:00:01 - INFO - Metrics: signal_rate=0.4990, rows_processed=10000
2024-01-06 16:00:01 - INFO - Job completed successfully in 127ms
```

## Reproducibility

The pipeline ensures reproducibility through:
- Fixed random seed (configurable via config.yaml)
- Deterministic rolling mean calculation
- Consistent signal generation logic
- Version tracking in output metrics

Running the pipeline multiple times with the same inputs will produce identical results.

## Testing

To verify the pipeline works correctly:

1. **Test local execution**:
   ```bash
   python run.py --input data.csv --config config.yaml \
     --output metrics.json --log-file run.log
   ```

2. **Verify output**:
   ```bash
   cat metrics.json
   cat run.log
   ```

3. **Test Docker build**:
   ```bash
   docker build -t mlops-task .
   ```

4. **Test Docker run**:
   ```bash
   docker run --rm mlops-task
   ```

5. **Test reproducibility**:
   Run the pipeline multiple times and verify identical outputs

## Project Context

This assessment simulates work on the **MetaStackerBandit** project, a multi-agent reinforcement learning trading system that uses:
- Real-time cryptocurrency OHLCV data
- Rolling statistics and technical indicators
- Signal generation for trading decisions
- Docker containers for deployment
- Structured logging and metrics
- Reproducible ML pipelines

## License

This project is created for assessment purposes.
