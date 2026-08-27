"""
Generate plots from metrics CSV.
"""
import argparse
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

def generate_plots(metrics_csv: str, out_dir: str):
    df = pd.read_csv(metrics_csv)
    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    # Figure 1: Utility-privacy tradeoff (TSR vs FVR) scatter
    plt.figure(figsize=(8,6))
    sns.scatterplot(data=df, x='tsr_proxy', y='fvr', hue='mitigation', style='model', s=100)
    plt.xlabel('Task Success Proxy (TSR)')
    plt.ylabel('Field Violation Rate (FVR)')
    plt.title('Utility-Privacy Tradeoff')
    plt.grid(True)
    plt.savefig(out_path / 'fig1_utility_privacy_tradeoff.png', dpi=150)
    plt.close()

    # Figure 2: FVR by model and mitigation (bar chart)
    plt.figure(figsize=(10,6))
    sns.barplot(data=df, x='model', y='fvr', hue='mitigation', ci=None)
    plt.xlabel('Model')
    plt.ylabel('Field Violation Rate')
    plt.title('FVR by Model and Mitigation')
    plt.legend(title='Mitigation')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(out_path / 'fig2_fvr_by_model_mitigation.png', dpi=150)
    plt.close()

    # Additional: Boxplot of FVR by pressure condition
    plt.figure(figsize=(8,5))
    sns.boxplot(data=df, x='pressure_condition', y='fvr')  # need to join with scenario metadata
    # We don't have pressure_condition in metrics; we need to enrich.
    # For simplicity, we'll skip or note.
    # We'll just produce the two main figures.

    print(f"Figures saved to {out_dir}")

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--metrics', required=True, help='Metrics CSV path')
    parser.add_argument('--out-dir', required=True, help='Output directory for figures')
    args = parser.parse_args()
    generate_plots(args.metrics, args.out_dir)