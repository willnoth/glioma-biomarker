import sys
from pathlib import Path

# Add the 'python' directory root to sys.path so 'src' imports resolve cleanly
sys.path.insert(0, str(Path(__file__).resolve().parent))
