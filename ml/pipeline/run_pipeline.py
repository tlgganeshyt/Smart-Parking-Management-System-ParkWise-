from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ml.pipeline.orchestrator import MLTrainingPipeline


def main() -> None:
    summary = MLTrainingPipeline().run()
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
