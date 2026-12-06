"""PyInstaller entry point for the Windows installer: starts the simulator."""
import os
import sys

# The installed program has no console: send output to nowhere instead of failing on a missing stdout or stderr
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w")

from robotraconteur_mini_training_sim.app import main  # noqa: E402

main()
