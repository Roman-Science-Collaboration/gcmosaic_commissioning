"""
Read the catalog schemas shipped with this package.

Each catalog has a directory under ``gcmosaic/schemas/`` with a ``catalog.yaml``
(name, bands, tables) and one YAML file per table. Column names containing
``{band}`` are per-band columns, expanded here for each of the catalog's bands.
"""
from importlib import resources

import yaml

# Data types a schema may use (Arrow / pandas names).
DTYPES = ('int8', 'int16', 'int32', 'int64', 'uint8', 'uint32', 'float32', 'float64',
          'bool', 'string')

# Keys every column entry must have.
COLUMN_KEYS = ('name', 'dtype', 'unit', 'description', 'group')


def _schema_root():
    """
    Locate the directory that holds the per-catalog schema directories.

    Returns
    -------
    root : importlib.resources.abc.Traversable
        The ``gcmosaic/schemas`` directory inside the installed package.
    """

    root = resources.files('gcmosaic').joinpath('schemas')

    return root


def _read_yaml(path):
    """
    Read one YAML file.

    Parameters
    ----------
    path : importlib.resources.abc.Traversable
        File to read.

    Returns
    -------
    data : dict
        The parsed contents.
    """

    with path.open('r', encoding='utf-8') as f:
        data = yaml.safe_load(f)

    return data


def list_catalogs():
    """
    List the catalogs that have a schema.

    Returns
    -------
    names : list of str
        Catalog names (directory names holding a ``catalog.yaml``), sorted.
    """

    root = _schema_root()

    # A catalog counts only once its catalog.yaml exists; placeholders do not.
    names = sorted(d.name for d in root.iterdir()
                   if d.is_dir() and d.joinpath('catalog.yaml').is_file())

    return names


def load_catalog_info(catalog):
    """
    Read a catalog's ``catalog.yaml``.

    Parameters
    ----------
    catalog : str
        Catalog name, e.g. ``'crowdphot'``.

    Returns
    -------
    info : dict
        Keys include ``name``, ``title``, ``status``, ``schema_version``,
        ``description``, ``bands`` (list of str) and ``tables`` (list of str).

    Raises
    ------
    ValueError
        If the catalog has no schema.
    """

    if catalog not in list_catalogs():
        raise ValueError(f'No schema for catalog {catalog!r}; '
                         f'known catalogs: {list_catalogs()}')

    info = _read_yaml(_schema_root().joinpath(catalog, 'catalog.yaml'))

    return info


def load_table(catalog, table):
    """
    Read one table's schema, with per-band names left as ``{band}``.

    Parameters
    ----------
    catalog : str
        Catalog name, e.g. ``'crowdphot'``.
    table : str
        Table name, e.g. ``'objects'`` or ``'lightcurve'``.

    Returns
    -------
    schema : dict
        Keys ``table``, ``title``, ``description`` and ``columns``, a list of
        dicts with the keys in ``COLUMN_KEYS`` (and optionally ``dictionary``).

    Raises
    ------
    ValueError
        If the table is not one of the catalog's tables.
    """

    info = load_catalog_info(catalog)
    if table not in info['tables']:
        raise ValueError(f'{catalog!r} has no table {table!r}; '
                         f'its tables are {info["tables"]}')

    schema = _read_yaml(_schema_root().joinpath(catalog, f'{table}.yaml'))

    return schema


def is_per_band(column):
    """
    Tell whether a column is repeated for each band.

    Parameters
    ----------
    column : dict
        One column entry from ``load_table``.

    Returns
    -------
    per_band : bool
        True if the name contains ``{band}``.
    """

    per_band = '{band}' in column['name']

    return per_band


def expand_columns(catalog, table, bands=None):
    """
    List a table's columns with per-band names filled in.

    Parameters
    ----------
    catalog : str
        Catalog name.
    table : str
        Table name.
    bands : list of str, optional
        Bands to expand per-band columns for. Default: all of the catalog's bands.

    Returns
    -------
    columns : list of dict
        One entry per actual column, in schema order. Per-band columns come band
        by band within each schema entry (``mag_F062``, ``mag_F087``, ...), and
        ``{band}`` is filled in in the name and the description. Each entry
        gains a ``band`` key (None for star-level columns).
    """

    schema = load_table(catalog, table)
    if bands is None:
        bands = load_catalog_info(catalog)['bands']

    columns = []
    for col in schema['columns']:
        # Star-level column: copy it as is.
        if not is_per_band(col):
            columns.append({**col, 'band': None})
            continue

        # Per-band column: one copy per band, with {band} filled in.
        for band in bands:
            columns.append({**col, 'band': band,
                            'name': col['name'].format(band=band),
                            'description': col['description'].replace('{band}', band)})

    return columns


def column_names(catalog, table, bands=None):
    """
    List a table's actual column names.

    Parameters
    ----------
    catalog : str
        Catalog name.
    table : str
        Table name.
    bands : list of str, optional
        Bands to expand per-band columns for. Default: all of the catalog's bands.

    Returns
    -------
    names : list of str
        Column names in schema order.
    """

    names = [c['name'] for c in expand_columns(catalog, table, bands=bands)]

    return names


def check_columns(catalog, table, dtypes, bands=None):
    """
    Compare a table's actual columns and types with its schema.

    Parameters
    ----------
    catalog : str
        Catalog name.
    table : str
        Table name.
    dtypes : dict
        Actual column name -> dtype name (one of ``DTYPES``), e.g. from a
        pandas DataFrame's ``dtypes`` mapped to these names.
    bands : list of str, optional
        Bands the catalog should have. Default: all of the catalog's bands.

    Returns
    -------
    problems : dict
        ``missing``: schema columns not in ``dtypes``; ``extra``: columns in
        ``dtypes`` not in the schema; ``wrong_dtype``: list of
        (name, expected, found). All empty if the table matches.
    """

    expected = {c['name']: c['dtype'] for c in expand_columns(catalog, table, bands=bands)}

    # Columns on one side only.
    missing = [n for n in expected if n not in dtypes]
    extra = [n for n in dtypes if n not in expected]

    # Columns on both sides whose types differ.
    wrong_dtype = [(n, expected[n], dtypes[n]) for n in expected
                   if n in dtypes and dtypes[n] != expected[n]]

    problems = {'missing': missing, 'extra': extra, 'wrong_dtype': wrong_dtype}

    return problems


def markdown_table(catalog, table):
    """
    Render a table's schema as Markdown, one sub-table per column group.

    Parameters
    ----------
    catalog : str
        Catalog name.
    table : str
        Table name.

    Returns
    -------
    text : str
        Markdown with a level-3 heading per group and a table of name, type,
        unit and meaning. Per-band columns are shown once, with ``{band}``.
    """

    schema = load_table(catalog, table)

    # Group the columns, keeping the order groups first appear in.
    groups = {}
    for col in schema['columns']:
        groups.setdefault(col['group'], []).append(col)

    lines = []
    for group, cols in groups.items():
        lines += [f'### {group}', '',
                  '| Column | Type | Unit | Meaning |',
                  '|---|---|---|---|']

        for col in cols:
            # Note dictionary encoding in the type cell.
            dtype = col['dtype'] + (' (dictionary)' if col.get('dictionary') else '')

            # Flatten folded YAML text and escape table pipes.
            desc = ' '.join(col['description'].split()).replace('|', r'\|')
            unit = col['unit'] if col['unit'] else '—'
            lines.append(f'| `{col["name"]}` | {dtype} | {unit} | {desc} |')

        lines.append('')

    text = '\n'.join(lines)

    return text
