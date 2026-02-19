import sys
from pathlib import Path

if __package__ is None:
    sys.path.append(str(Path(__file__).resolve().parents[1]))

from demo_tests.demo_runner import run_endpoint


if __name__ == '__main__':
    run_endpoint('config_switch_dependencies_root')
