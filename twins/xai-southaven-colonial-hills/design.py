#!/usr/bin/env python3
"""Real-site twin: built by tools/realsite.py from site.json and osm_geom.json."""
import os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
subprocess.run([sys.executable, os.path.join(ROOT, "tools", "realsite.py"), "build", "xai-southaven-colonial-hills"], check=True)
