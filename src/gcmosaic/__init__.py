"""
Utilities for the Roman Galactic Center (GC) mosaic catalogs.
"""
from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version('gcmosaic')
except PackageNotFoundError:
    __version__ = 'unknown'
