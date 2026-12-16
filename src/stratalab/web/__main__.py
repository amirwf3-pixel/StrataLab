"""Allow ``python -m stratalab.web`` to launch the interface.

This is the fallback for an environment where the ``stratalab-web`` console
script is not on the path. Both entry points call the same launcher, and both
default to the loopback interface.
"""

from __future__ import annotations

from stratalab.web.app import main

if __name__ == "__main__":
    raise SystemExit(main())
