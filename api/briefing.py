import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from _lib.http import Handler as handler  # noqa: E402,F401  (Vercel looks for a class named "handler")
