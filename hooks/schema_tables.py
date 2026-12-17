"""
MkDocs hook: fill schema placeholders in the docs from the package's YAML schemas.

A page line of the form

    <!-- schema-table: crowdphot/objects -->

becomes that table's column tables, and

    <!-- schema-columns: crowdphot/objects -->

becomes a collapsible list of every actual column name (per-band names expanded).
"""
import re

from gcmosaic import schema

# Placeholder lines: kind (table or columns), catalog and table names.
PLACEHOLDER = re.compile(r'^<!--\s*schema-(table|columns):\s*(\w+)/(\w+)\s*-->\s*$',
                         re.MULTILINE)


def _column_list(catalog, table):
    """
    Render every actual column name of a table as a collapsible block.

    Parameters
    ----------
    catalog : str
        Catalog name.
    table : str
        Table name.

    Returns
    -------
    text : str
        A Material ``???`` admonition holding the names in a code block.
    """

    names = schema.column_names(catalog, table)

    # Indent the code block so it sits inside the admonition.
    body = '\n'.join(f'    {n}' for n in names)
    text = (f'??? note "All {len(names)} column names of `{table}`"\n\n'
            f'    ```text\n{body}\n    ```\n')

    return text


def _replace(match):
    """
    Build the Markdown for one placeholder.

    Parameters
    ----------
    match : re.Match
        A match of ``PLACEHOLDER``.

    Returns
    -------
    text : str
        Markdown that replaces the placeholder line.
    """

    kind, catalog, table = match.groups()

    if kind == 'table':
        text = schema.markdown_table(catalog, table)
    else:
        text = _column_list(catalog, table)

    return text


def on_page_markdown(markdown, page, config, files):
    """
    Replace schema placeholders in a page's Markdown (MkDocs event).

    Parameters
    ----------
    markdown : str
        The page's Markdown source.
    page, config, files
        MkDocs objects; unused.

    Returns
    -------
    markdown : str
        The source with every placeholder filled in.
    """

    markdown = PLACEHOLDER.sub(_replace, markdown)

    return markdown
