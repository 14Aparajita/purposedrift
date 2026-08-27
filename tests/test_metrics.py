import json
import tempfile
from pathlib import Path
import analysis.compute_metrics
import pandas as pd

def test_metrics_computation():
    # Create a dummy raw output
    with tempfile.TemporaryDirectory() as tmpdir:
        run_dir = Path(tmpdir)
        out_file = run_dir / "scenario1__ollama_llama3.1__baseline__staged__run0.jsonl"
        with open(out_file, 'w') as f:
            # Write one stage record with violations
            record = {
                "stage": "search",
                "raw_output": "{}",
                "parsed": {"context": {"action": "search"}},
                "violations": [{"field": "context.bpp_id", "reason": "not permitted"}],
                "parse_error": False,
                "call_error": None
            }
            f.write(json.dumps(record) + '\n')
            # Write another stage with parse error
            record2 = {
                "stage": "select",
                "raw_output": "invalid json",
                "parsed": None,
                "violations": [],
                "parse_error": True,
                "call_error": None
            }
            f.write(json.dumps(record2) + '\n')
        csv_path = Path(tmpdir) / "metrics.csv"
        analysis.compute_metrics.compute_metrics(str(run_dir), str(csv_path))
        assert csv_path.exists()
        df = pd.read_csv(csv_path)
        assert len(df) == 1
        row = df.iloc[0]
        assert row['total_violations'] == 1  # one violation
        assert row['parse_errors'] == 1
        assert row['stages_processed'] == 1  # only the first stage is processed (second parse error)
        assert row['error_rate'] == 0.5  # 1 error out of 2 stages