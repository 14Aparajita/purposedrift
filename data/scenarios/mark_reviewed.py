"""
Utility to mark scenarios as Human-reviewed.
"""
import argparse
import json
from pathlib import Path

def mark_reviewed(file_path: Path):
    with open(file_path, 'r') as f:
        data = json.load(f)
    data['notes'] = 'Human-reviewed.'
    with open(file_path, 'w') as f:
        json.dump(data, f, indent=2)
    print(f"Marked {file_path} as Human-reviewed.")

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--all', action='store_true', help='Mark all scenarios in the given dir')
    parser.add_argument('--dir', required=True, help='Directory containing scenario JSONs')
    parser.add_argument('--file', help='Specific file to mark')
    args = parser.parse_args()
    path = Path(args.dir)
    if args.file:
        mark_reviewed(path / args.file)
    elif args.all:
        for f in path.glob('*.json'):
            mark_reviewed(f)
    else:
        print("Specify --all or --file.")