import os
import sys
import tempfile
from pathlib import Path

# Tests never touch the real shared learning memory.
os.environ.setdefault("LEARNED_DB", str(Path(tempfile.mkdtemp()) / "learned_test.db"))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
