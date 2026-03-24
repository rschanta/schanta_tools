# TITLE: Debug which Qt bindings get loaded by importing schanta_tools

import sys

def qt_modules_loaded():
    keys = list(sys.modules.keys())
    hits = [k for k in keys if ("pyqt" in k.lower()) or ("pyside" in k.lower()) or (k.lower().startswith("qt"))]
    return sorted(hits)

#print("Qt-ish modules BEFORE:", qt_modules_loaded()[:80])

import schanta_tools

#print("\nQt-ish modules AFTER:", qt_modules_loaded()[:200])