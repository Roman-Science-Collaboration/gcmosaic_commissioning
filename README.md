# gcmosaic_commissioning

Documentation, Python utilities and example notebooks for the catalogs of the Roman
Galactic Center (GC) mosaic.

- **Documentation:** <https://roman-science-collaboration.github.io/gcmosaic_commissioning/>
  (catalog descriptions and schemas, access, skycells, known issues).
- **Package:** `gcmosaic` (`src/gcmosaic/`): catalog locations on the Roman Research Nexus and
  the catalog schemas, readable from Python.
- **Notebooks:** `notebooks/`, one directory per catalog: loading a catalog, a color-magnitude
  diagram, and lightcurves.

The catalogs themselves live on the Roman Research Nexus (`/teams/gcmosaic/`), not here.

> **Status:** the CrowdPhot stacked catalog is in production and its schema is a draft. The
> rst1pass catalog has a placeholder. Expect changes until the first release.

## Install

```bash
pip install "gcmosaic[catalog] @ git+https://github.com/Roman-Science-Collaboration/gcmosaic_commissioning"
```

For development:

```bash
git clone git@github.com:Roman-Science-Collaboration/gcmosaic_commissioning.git
cd gcmosaic_commissioning
pip install -e ".[catalog,docs,test]"
pytest
mkdocs serve        # preview the site at http://127.0.0.1:8000
```

## Layout

| Path | Contents |
|---|---|
| `src/gcmosaic/schemas/<catalog>/` | Column definitions (YAML), the single source for the docs' schema tables and for output checks |
| `src/gcmosaic/` | Python utilities |
| `docs/` | Site source (MkDocs Material); `docs/catalogs/<catalog>/` per catalog |
| `hooks/schema_tables.py` | Fills the schema tables in the docs from the YAML at build time |
| `notebooks/<catalog>/` | Example notebooks |
| `tests/` | Tests of the package and schemas |

Each catalog (`crowdphot`, `rst1pass`) has its own directory in `schemas/`, `docs/catalogs/` and
`notebooks/`, so a new catalog is added beside the others.

## Changing the schema

Edit the YAML under `src/gcmosaic/schemas/<catalog>/`, run `pytest`, and note the change in
`docs/changelog.md`. The docs pick up the change on the next build.
