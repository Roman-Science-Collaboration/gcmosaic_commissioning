"""
Where the GC mosaic catalogs live on the Roman Research Nexus.
"""
from pathlib import Path

# Team directory of the GC mosaic on the Nexus.
NEXUS_ROOT = Path('/teams/gcmosaic')

# Location and status of each catalog. A catalog's path exists only once it has
# been written; rst1pass is listed for its per-image catalogs, not yet HATS.
CATALOGS = {
    'crowdphot': {
        'path': NEXUS_ROOT / 'crowdphot_stack' / 'gc_mosaic_crowdphot',
        'format': 'HATS collection',
        'status': 'in production',
    },
    'rst1pass': {
        'path': NEXUS_ROOT / 'rst1pass_overlap' / 'catalogs',
        'format': 'per-image catalogs',
        'status': 'per-image catalogs only; stacked catalog to be decided',
    },
}


def on_nexus():
    """
    Tell whether this machine sees the GC mosaic team directory.

    Returns
    -------
    found : bool
        True if ``NEXUS_ROOT`` exists.
    """

    found = NEXUS_ROOT.is_dir()

    return found


def catalog_path(catalog, must_exist=False):
    """
    Get a catalog's location on the Nexus.

    Parameters
    ----------
    catalog : str
        Catalog name, one of ``CATALOGS``.
    must_exist : bool, optional
        If True, raise when the path is not there (not on the Nexus, or the
        catalog not yet written).

    Returns
    -------
    path : pathlib.Path
        The catalog's directory.

    Raises
    ------
    ValueError
        If the catalog is unknown.
    FileNotFoundError
        If ``must_exist`` is True and the path does not exist.
    """

    if catalog not in CATALOGS:
        raise ValueError(f'Unknown catalog {catalog!r}; known: {list(CATALOGS)}')

    path = CATALOGS[catalog]['path']

    # Say why the path is missing: off the Nexus, or not yet written.
    if must_exist and not path.exists():
        where = 'not yet written' if on_nexus() else f'{NEXUS_ROOT} not found'
        raise FileNotFoundError(f'{path} does not exist ({where})')

    return path
