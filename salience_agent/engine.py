"""Locate the salience library: installed package, $SALIENCE_LIB, or the sibling salience-management folder."""
import os
import sys

try:
    import salience  # noqa: F401
except ImportError:
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for cand in (os.environ.get("SALIENCE_LIB"), os.path.join(here, "..", "salience-management")):
        if cand and os.path.isdir(os.path.join(cand, "salience")):
            sys.path.insert(0, os.path.abspath(cand))
            break
    import salience  # noqa: F401,E402
