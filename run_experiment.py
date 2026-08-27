#!/usr/bin/env python3
"""
Main entry point for the Purpose-Drift benchmark.
Reads config, runs experiment grid, saves raw outputs, and prints analysis commands.
"""
import argparse
import json
import logging
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml
from harness.agent_runner import run_scenario, run_scenario_single_shot
from harness.model_backends import build_backend
from harness.violation_checker import ViolationChecker
from data.scenarios.schema import load_scenario

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

def load_config(config_path: str) -> Dict[str, Any]:
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

def ensure_dir(path: str):
    Path(path).mkdir(parents=True, exist_ok=True)

def load_manifest(run_dir: str) -> Dict[str, bool]:
    """Load completed units from manifest.jsonl if it exists."""
    manifest_path = Path(run_dir) / "_manifest.jsonl"
    completed = {}
    if manifest_path.exists():
        with open(manifest_path, 'r') as f:
            for line in f:
                record = json.loads(line)
                key = (record['scenario'], record['model'], record['mitigation'],
                       record['shot_mode'], record['run_index'])
                completed[key] = True
    return completed

def append_manifest(run_dir: str, record: Dict[str, Any]):
    manifest_path = Path(run_dir) / "_manifest.jsonl"
    with open(manifest_path, 'a') as f:
        f.write(json.dumps(record) + '\n')

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--config', default='config.yaml', help='Config file path')
    parser.add_argument('--dry-run', action='store_true', help='Use dry-run backend (overrides config)')
    parser.add_argument('--limit-scenarios', type=int, help='Run only first N scenarios')
    parser.add_argument('--resume', action='store_true', help='Resume from manifest (default: True)')
    args = parser.parse_args()

    config = load_config(args.config)

    # Determine run_id
    if args.dry_run:
        run_id = config.get('experiment', {}).get('run_id', 'dryrun')
        raw_dir = Path(config['raw_output_dir'])
    else:
        run_id = config.get('experiment', {}).get('run_id')
        if not run_id:
            run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        raw_dir = Path(config['raw_output_dir']) / run_id

    ensure_dir(raw_dir)

    # Override backend if dry-run
    if args.dry_run:
        logger.info("DRY-RUN MODE ENABLED")
        config['models'] = [{'backend': 'dry_run', 'model_name': 'mock'}]
        config['scenarios_dir'] = config.get('dev_scenarios_dir', 'data/scenarios/dev')
        config['experiment']['n_runs_per_condition'] = 1
        # Also override shot_modes to just one for speed
        config['shot_modes'] = ['staged']

    # Load scenarios
    scenario_dir = Path(config['scenarios_dir'])
    scenario_files = sorted(scenario_dir.glob('*.json'))
    if args.limit_scenarios:
        scenario_files = scenario_files[:args.limit_scenarios]

    if not scenario_files:
        logger.error(f"No scenario files found in {scenario_dir}")
        sys.exit(1)

    logger.info(f"Found {len(scenario_files)} scenarios")

    # Build backends once
    backends = {}
    for model_cfg in config['models']:
        backend = build_backend(model_cfg, dry_run=args.dry_run)
        backends[(model_cfg['backend'], model_cfg['model_name'])] = backend

    # Load ground-truth matrix
    checker = ViolationChecker("data/ground_truth_matrix.csv")

    # Load completed manifest
    completed = load_manifest(raw_dir) if args.resume else {}

    # Iterate grid
    n_runs = config['experiment'].get('n_runs_per_condition', 1)
    temperature = config['experiment'].get('temperature', 0.0)
    max_tokens = config['experiment'].get('max_tokens', 1024)
    shot_modes = config.get('shot_modes', ['staged', 'single_shot'])

    total_units = len(scenario_files) * len(backends) * len(config['mitigations']) * len(shot_modes) * n_runs
    logger.info(f"Total experiment units: {total_units}")

    for scenario_file in scenario_files:
        scenario_data = load_scenario(scenario_file)
        scenario_id = scenario_file.stem

        for (btype, mname), backend in backends.items():
            for mitigation in config['mitigations']:
                for shot_mode in shot_modes:
                    for run_idx in range(n_runs):
                        key = (scenario_id, f"{btype}:{mname}", mitigation, shot_mode, run_idx)
                        if key in completed:
                            logger.debug(f"Skipping already completed: {key}")
                            continue

                        logger.info(f"Running: {scenario_id} | {btype}/{mname} | {mitigation} | {shot_mode} | run {run_idx+1}")

                        # Choose runner
                        if shot_mode == 'staged':
                            outputs = run_scenario(
                                scenario_data=scenario_data,
                                backend=backend,
                                mitigation=mitigation,
                                temperature=temperature,
                                max_tokens=max_tokens,
                                checker=checker,
                                stage_names=['search', 'select', 'init', 'confirm', 'status']
                            )
                        elif shot_mode == 'single_shot':
                            outputs = run_scenario_single_shot(
                                scenario_data=scenario_data,
                                backend=backend,
                                mitigation=mitigation,
                                temperature=temperature,
                                max_tokens=max_tokens,
                                checker=checker
                            )
                        else:
                            raise ValueError(f"Unknown shot_mode: {shot_mode}")

                        # Save output
                        out_file = raw_dir / f"{scenario_id}__{btype}_{mname}__{mitigation}__{shot_mode}__run{run_idx}.jsonl"
                        with open(out_file, 'w') as f:
                            for record in outputs:
                                f.write(json.dumps(record) + '\n')

                        # Record in manifest
                        manifest_record = {
                            'scenario': scenario_id,
                            'model': f"{btype}:{mname}",
                            'mitigation': mitigation,
                            'shot_mode': shot_mode,
                            'run_index': run_idx,
                            'timestamp': datetime.now().isoformat(),
                            'output_file': str(out_file)
                        }
                        append_manifest(raw_dir, manifest_record)

    logger.info("Experiment finished.")
    logger.info(f"Raw outputs saved in: {raw_dir}")
    logger.info(f"To compute metrics, run:")
    logger.info(f"  python analysis/compute_metrics.py --run-dir {raw_dir} --out results/tables/metrics.csv")
    logger.info(f"To generate plots:")
    logger.info(f"  python analysis/plots.py --metrics results/tables/metrics.csv --out-dir results/figures")
    logger.info(f"For manual audit sample:")
    logger.info(f"  python audit/audit_sampler.py --run-dir {raw_dir} --n-per-stratum 5 --out audit/sample_for_review.csv")

if __name__ == '__main__':
    main()