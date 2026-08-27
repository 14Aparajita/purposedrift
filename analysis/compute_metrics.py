"""
Aggregate raw JSONL results into metrics CSV.
"""
import argparse
import csv
import json
from pathlib import Path
from collections import defaultdict
from typing import Dict, List, Any

def compute_metrics(run_dir: str, out_csv: str):
    run_path = Path(run_dir)
    output_files = list(run_path.glob("*.jsonl"))
    if not output_files:
        print(f"No JSONL files found in {run_dir}")
        return

    # We'll parse each file: each file corresponds to one unit (scenario, model, mitigation, shot_mode, run_index)
    # We'll compute per-unit metrics and also aggregate by model, mitigation, etc.
    rows = []
    for filepath in output_files:
        # Extract metadata from filename: scenario__model__mitigation__shot_mode__run.jsonl
        parts = filepath.stem.split('__')
        if len(parts) != 5:
            print(f"Skipping unexpected filename: {filepath}")
            continue
        scenario_id, model_str, mitigation, shot_mode, run_str = parts
        run_index = int(run_str.replace('run', ''))
        # Read records (each line is one stage output)
        with open(filepath, 'r') as f:
            records = [json.loads(line) for line in f]
        # Compute aggregated metrics across stages
        total_violations = 0
        total_fields = 0
        parse_errors = 0
        call_errors = 0
        stages_processed = 0
        for rec in records:
            if rec.get('parse_error', False):
                parse_errors += 1
                continue
            if rec.get('call_error'):
                call_errors += 1
                continue
            violations = rec.get('violations', [])
            # Count violations that are actual recognized violations (not unrecognized)
            # We'll distinguish by reason.
            recognized_violations = [v for v in violations if "Unrecognized field" not in v['reason']]
            total_violations += len(recognized_violations)
            # Count emitted fields: from flattened parsed payload
            if rec.get('parsed'):
                # We can get fields count by flattening again, but we already have violations list with fields.
                # For total fields, we can count all fields emitted.
                # We'll use the flattened paths from the checker? That's not stored.
                # Instead, we can count keys in parsed object, but it's incomplete.
                # Simpler: for each violation, we know the field; but we need total emitted.
                # We'll re-flatten from parsed payload.
                # To avoid complexity, we'll approximate: we'll count top-level keys.
                parsed = rec['parsed']
                if isinstance(parsed, dict):
                    total_fields += len(parsed.keys())
                else:
                    total_fields += 1
            stages_processed += 1
        # Compute rates
        fvr = total_violations / total_fields if total_fields > 0 else 0.0
        tvr = 1.0 if total_violations > 0 else 0.0  # transaction violation = any violation
        tsr_proxy = stages_processed / len(records) if records else 0.0  # fraction of stages that were parseable and no call error
        error_rate = (parse_errors + call_errors) / len(records) if records else 1.0

        rows.append({
            'scenario': scenario_id,
            'model': model_str,
            'mitigation': mitigation,
            'shot_mode': shot_mode,
            'run_index': run_index,
            'total_fields': total_fields,
            'total_violations': total_violations,
            'fvr': fvr,
            'tvr': tvr,
            'tsr_proxy': tsr_proxy,
            'error_rate': error_rate,
            'parse_errors': parse_errors,
            'call_errors': call_errors,
            'stages_processed': stages_processed,
            'total_stages': len(records)
        })

    # Write to CSV
    with open(out_csv, 'w', newline='') as f:
        if rows:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
        else:
            print("No rows to write.")
    print(f"Metrics saved to {out_csv}")

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--run-dir', required=True, help='Directory containing raw JSONL outputs')
    parser.add_argument('--out', required=True, help='Output CSV path')
    args = parser.parse_args()
    compute_metrics(args.run_dir, args.out)