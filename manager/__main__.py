"""Run the read-only manager CLI as a package."""
import sys
if sys.version_info < (3, 11):
    sys.exit('error: Python 3.11 or newer is required; try python3.11 -B -m manager')

from .cli import main

if __name__ == '__main__':
    sys.exit(main())
