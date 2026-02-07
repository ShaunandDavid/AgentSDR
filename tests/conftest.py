from __future__ import annotations

import pathlib
import sys


ROOT = pathlib.Path(__file__).resolve().parents[1]
WORKER_PATH = ROOT / "worker-service"
if str(WORKER_PATH) not in sys.path:
    sys.path.insert(0, str(WORKER_PATH))
