"""
Tests of the schema YAML files and gcmosaic.schema.
"""
import pytest

from gcmosaic import paths, schema


def _all_tables():
    """
    List every (catalog, table) pair that has a schema.

    Returns
    -------
    pairs : list of tuple of str
        (catalog, table) for each table of each catalog.
    """

    pairs = [(cat, tab) for cat in schema.list_catalogs()
             for tab in schema.load_catalog_info(cat)['tables']]

    return pairs


def test_crowdphot_listed():
    """The CrowdPhot schema is found; placeholders without catalog.yaml are not."""

    cats = schema.list_catalogs()
    assert 'crowdphot' in cats
    assert 'rst1pass' not in cats

    return None


@pytest.mark.parametrize('catalog, table', _all_tables())
def test_columns_well_formed(catalog, table):
    """Every column has the required keys, a known dtype and a string unit."""

    for col in schema.load_table(catalog, table)['columns']:
        missing = [k for k in schema.COLUMN_KEYS if k not in col]
        assert not missing, f'{col.get("name")}: missing {missing}'
        assert col['dtype'] in schema.DTYPES, f'{col["name"]}: dtype {col["dtype"]}'
        assert isinstance(col['unit'], str), f'{col["name"]}: unit must be a string'

        # Dictionary encoding only makes sense for strings.
        if col.get('dictionary'):
            assert col['dtype'] == 'string', f'{col["name"]}: dictionary on non-string'

    return None


@pytest.mark.parametrize('catalog, table', _all_tables())
def test_expanded_names_unique(catalog, table):
    """No two actual columns share a name after per-band expansion."""

    names = schema.column_names(catalog, table)
    dupes = sorted({n for n in names if names.count(n) > 1})
    assert not dupes, f'duplicate columns: {dupes}'

    # No placeholder survives expansion.
    assert not [n for n in names if '{' in n]

    return None


def test_crowdphot_objects_counts():
    """objects has 28 per-band columns for each of 8 bands, plus the star-level ones."""

    info = schema.load_catalog_info('crowdphot')
    cols = schema.load_table('crowdphot', 'objects')['columns']
    n_band_cols = sum(schema.is_per_band(c) for c in cols)

    assert len(info['bands']) == 8
    assert n_band_cols == 28
    assert len(schema.column_names('crowdphot', 'objects')) == (
        len(cols) - n_band_cols + n_band_cols * 8)

    # Key columns users rely on.
    names = schema.column_names('crowdphot', 'objects')
    for name in ('star_id', 'ra', 'dec', 'ruwe', 'skycell', 'mag_F146', 'var_F213'):
        assert name in names

    return None


def test_check_columns():
    """check_columns reports missing, extra and mistyped columns."""

    cols = schema.expand_columns('crowdphot', 'lightcurve')
    dtypes = {c['name']: c['dtype'] for c in cols}

    # A matching table has no problems.
    ok = schema.check_columns('crowdphot', 'lightcurve', dtypes)
    assert ok == {'missing': [], 'extra': [], 'wrong_dtype': []}

    # Drop one column, add one, and change one type.
    bad = dict(dtypes)
    del bad['mag']
    bad['flux'] = 'float32'
    bad['mjd'] = 'float32'
    found = schema.check_columns('crowdphot', 'lightcurve', bad)
    assert found['missing'] == ['mag']
    assert found['extra'] == ['flux']
    assert found['wrong_dtype'] == [('mjd', 'float64', 'float32')]

    return None


def test_markdown_table():
    """The Markdown rendering has one row per schema entry."""

    text = schema.markdown_table('crowdphot', 'objects')
    n_entries = len(schema.load_table('crowdphot', 'objects')['columns'])
    n_rows = sum(1 for line in text.splitlines() if line.startswith('| `'))

    assert n_rows == n_entries
    assert '`mag_{band}`' in text

    return None


def test_catalog_path():
    """catalog_path knows the catalogs and raises for unknown names."""

    assert paths.catalog_path('crowdphot').name == 'gc_mosaic_crowdphot'
    with pytest.raises(ValueError):
        paths.catalog_path('nope')

    return None


@pytest.mark.parametrize('table', ['objects', 'lightcurve'])
def test_schema_page_overview(table):
    """The overview table on the schema page lists exactly the schema's columns."""

    import re
    from pathlib import Path

    # Read the docs page that holds the hand-written overview tables.
    repo = Path(__file__).resolve().parents[1]
    page = (repo / 'docs' / 'catalogs' / 'crowdphot' / 'schema.md').read_text()

    # Cut out the overview section of this table: from its heading to the next heading.
    start = page.index(f'### `{table}`:')
    end = page.index('\n#', start + 1)
    section = page[start:end]

    # Column names are the backticked words in the second cell of each table row.
    listed = set()
    for line in section.splitlines():
        cells = line.split('|')
        if line.startswith('| ') and len(cells) > 3 and '`' in cells[2]:
            listed.update(re.findall(r'`([^`]+)`', cells[2]))

    # The nested column is listed in the objects overview but is not an objects column.
    listed.discard('lightcurve')

    names = {c['name'] for c in schema.load_table('crowdphot', table)['columns']}
    assert listed == names, (f'missing {sorted(names - listed)}, '
                             f'extra {sorted(listed - names)}')

    return None
