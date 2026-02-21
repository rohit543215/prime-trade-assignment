#!/usr/bin/env python3
"""
MLOps Pipeline - Cryptocurrency Signal Generation
Processes OHLCV data to generate trading signals based on rolling mean analysis.
"""

import argparse
import json
import logging
import sys
import time
from pathlib import Path
from typing import Dict, Any

import numpy as np
import pandas as pd
import yaml


def setup_logging(log_file: str) -> logging.Logger:
    """Configure logging to file and console."""
    logger = logging.getLogger(__name__)
    logger.setLevel(logging.INFO)
    
    # File handler
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(logging.INFO)
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    
    # Formatter
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s',
                                  datefmt='%Y-%m-%d %H:%M:%S')
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    return logger


def load_config(config_path: str, logger: logging.Logger) -> Dict[str, Any]:
    """Load and validate configuration from YAML file."""
    try:
        config_file = Path(config_path)
        if not config_file.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
        
        with open(config_file, 'r') as f:
            config = yaml.safe_load(f)
        
        # Validate required fields
        required_fields = ['seed', 'window', 'version']
        for field in required_fields:
            if field not in config:
                raise ValueError(f"Missing required field in config: {field}")
        
        logger.info(f"Config loaded: seed={config['seed']}, window={config['window']}, version={config['version']}")
        return config
    
    except Exception as e:
        logger.error(f"Failed to load configuration: {str(e)}")
        raise


def load_data(input_path: str, logger: logging.Logger) -> pd.DataFrame:
    """Load and validate input CSV data."""
    try:
        input_file = Path(input_path)
        if not input_file.exists():
            raise FileNotFoundError(f"Input file not found: {input_path}")
        
        df = pd.read_csv(input_file)
        
        if df.empty:
            raise ValueError("Input file is empty")
        
        if 'close' not in df.columns:
            raise ValueError("Required column 'close' not found in dataset")
        
        logger.info(f"Data loaded: {len(df)} rows")
        return df
    
    except Exception as e:
        logger.error(f"Failed to load data: {str(e)}")
        raise


def calculate_rolling_mean(df: pd.DataFrame, window: int, logger: logging.Logger) -> pd.DataFrame:
    """Calculate rolling mean on close prices."""
    df['rolling_mean'] = df['close'].rolling(window=window, min_periods=1).mean()
    logger.info(f"Rolling mean calculated with window={window}")
    return df


def generate_signals(df: pd.DataFrame, logger: logging.Logger) -> pd.DataFrame:
    """Generate trading signals based on close price vs rolling mean."""
    df['signal'] = (df['close'] > df['rolling_mean']).astype(int)
    logger.info("Signals generated")
    return df


def calculate_metrics(df: pd.DataFrame, config: Dict[str, Any], 
                     latency_ms: int, logger: logging.Logger) -> Dict[str, Any]:
    """Calculate and format output metrics."""
    rows_processed = len(df)
    signal_rate = df['signal'].mean()
    
    metrics = {
        "version": config['version'],
        "rows_processed": rows_processed,
        "metric": "signal_rate",
        "value": round(signal_rate, 4),
        "latency_ms": latency_ms,
        "seed": config['seed'],
        "status": "success"
    }
    
    logger.info(f"Metrics: signal_rate={signal_rate:.4f}, rows_processed={rows_processed}")
    return metrics


def write_output(output_path: str, metrics: Dict[str, Any], logger: logging.Logger) -> None:
    """Write metrics to JSON file."""
    try:
        with open(output_path, 'w') as f:
            json.dump(metrics, f, indent=2)
        logger.info(f"Metrics written to {output_path}")
    except Exception as e:
        logger.error(f"Failed to write output: {str(e)}")
        raise


def create_error_output(version: str, error_message: str) -> Dict[str, Any]:
    """Create error output format."""
    return {
        "version": version,
        "status": "error",
        "error_message": error_message
    }


def main():
    """Main execution pipeline."""
    parser = argparse.ArgumentParser(description='MLOps Pipeline for Signal Generation')
    parser.add_argument('--input', required=True, help='Path to input CSV file')
    parser.add_argument('--config', required=True, help='Path to config YAML file')
    parser.add_argument('--output', required=True, help='Path to output JSON file')
    parser.add_argument('--log-file', required=True, help='Path to log file')
    
    args = parser.parse_args()
    
    # Setup logging
    logger = setup_logging(args.log_file)
    logger.info("Job started")
    
    start_time = time.time()
    
    try:
        # Load configuration
        config = load_config(args.config, logger)
        
        # Set random seed for reproducibility
        np.random.seed(config['seed'])
        logger.info(f"Random seed set to {config['seed']}")
        
        # Load data
        df = load_data(args.input, logger)
        
        # Calculate rolling mean
        df = calculate_rolling_mean(df, config['window'], logger)
        
        # Generate signals
        df = generate_signals(df, logger)
        
        # Calculate execution time
        end_time = time.time()
        latency_ms = int((end_time - start_time) * 1000)
        
        # Calculate metrics
        metrics = calculate_metrics(df, config, latency_ms, logger)
        
        # Write output
        write_output(args.output, metrics, logger)
        
        logger.info(f"Job completed successfully in {latency_ms}ms")
        
        # Print metrics to stdout for Docker
        print("\n=== FINAL METRICS ===")
        print(json.dumps(metrics, indent=2))
        
        sys.exit(0)
    
    except Exception as e:
        error_message = str(e)
        logger.error(f"Job failed: {error_message}")
        
        # Try to get version from config, default to "v1"
        version = "v1"
        try:
            with open(args.config, 'r') as f:
                config = yaml.safe_load(f)
                version = config.get('version', 'v1')
        except:
            pass
        
        error_output = create_error_output(version, error_message)
        
        try:
            write_output(args.output, error_output, logger)
        except:
            pass
        
        sys.exit(1)


if __name__ == "__main__":
    main()
