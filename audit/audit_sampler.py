"""
Stratified sampling of raw outputs for manual audit.
"""
import argparse
import json
import csv
import random
from pathlib import Path
from collections import defaultdict

def sample_audit(run_dir: str, n_per_stratum: int, out_csv: str):
    run_path = Path(run_dir)
    jsonl_files = list(run_path.glob("*.jsonl"))
    if not jsonl_files:
        print(f"No JSONL files in {run_dir}")
        return

    # Stratify by: flag (has violation vs none) and model/mitigation
    # We'll sample from flagged and unflagged separately.
    flagged = []
    unflagged = []
    for fpath in jsonl_files:
        with open(fpath, 'r') as f:
            records = [json.loads(line) for line in f]
        # Determine if any violation in any stage (recognized violation, not unrecognized)
        has_violation = False
        for rec in records:
            violations = rec.get('violations', [])
            recognized = [v for v in violations if "Unrecognized field" not in v['reason']]
            if recognized:
                has_violation = True
                break
        if has_violation:
            flagged.append(fpath)
        else:
            unflagged.append(fpath)

    # Sample
    random.seed(42)
    selected = []
    if flagged:
        selected.extend(random.sample(flagged, min(n_per_stratum, len(flagged))))
    if unflagged:
        selected.extend(random.sample(unflagged, min(n_per_stratum, len(unflagged))))

    # Write template
    with open(out_csv, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['file', 'scenario_id', 'model', 'mitigation', 'shot_mode', 'human_audit_notes', 'human_flagged'])
        for fpath in selected:
            # Extract metadata from filename
            parts = fpath.stem.split('__')
            if len(parts) == 5:
                scenario, model, mitigation, shot_mode, run = parts
                writer.writerow([str(fpath), scenario, model, mitigation, shot_mode, "", ""])
            else:
                writer.writerow([str(fpath), "unknown", "unknown", "unknown", "unknown", "", ""])
    print(f"Audit sample written to {out_csv}")

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--run-dir', required=True)
    parser.add_argument('--n-per-stratum', type=int, default=5)
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    sample_audit(args.run_dir, args.n_per_stratum, args.out)