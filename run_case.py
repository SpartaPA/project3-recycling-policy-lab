"""Read one anonymous observation and invoke the team's public entry point."""
import argparse
import json
from pathlib import Path

from exercise import decide

parser = argparse.ArgumentParser()
parser.add_argument("scene", choices=("01", "02", "03"))
parser.add_argument("--inspect", action="store_true")
args = parser.parse_args()
folder = Path(__file__).resolve().parent / "observations" / args.scene
inputs = json.loads((folder / "input.json").read_text())
if args.inspect:
    print(json.dumps(inputs, indent=2, ensure_ascii=False))
else:
    try:
        result = decide(**inputs)
    except NotImplementedError:
        parser.exit(2, "exercise.py에 팀의 decide 함수를 구현하세요.\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))
