"""Every test reads made-up prices: those of real shops are not to be in the repository (D-84).

The folder is made before any test imports `accuracy`, which looks up its place once. It replaces
a folder set outside, so that the tests say the same on every machine.
"""

import atexit
import os
import tempfile
from pathlib import Path

_folder = tempfile.TemporaryDirectory(prefix="made-up-prices-")
atexit.register(_folder.cleanup)
MADE_UP = Path(_folder.name).resolve()
os.environ["SMART_BUFFET_ACCURACY_DATA"] = str(MADE_UP)

from accuracy.synthetic import write  # noqa: E402

TRUTH = write(MADE_UP)
