"""Wypisuje wersje do wklejenia w README (Python, clipspy, system)."""
import platform
import sys
from importlib import metadata

print("Python:", sys.version.split()[0])
try:
    print("clipspy:", metadata.version("clipspy"))
except metadata.PackageNotFoundError:
    print("clipspy: (niezainstalowany)")
print("System:", platform.platform())
