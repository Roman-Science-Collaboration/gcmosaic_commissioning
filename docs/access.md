# Access

The catalogs live on the Roman Research Nexus, in the GC
mosaic team directory, `/teams/gcmosaic/`. They are large (the CrowdPhot collection is expected to
be several hundred GB), so we work with them in place, on the Nexus, with
[LSDB](https://docs.lsdb.io).

| Catalog | Location | Format |
|---|---|---|
| CrowdPhot | `/teams/gcmosaic/crowdphot_stack/gc_mosaic_crowdphot/` | HATS collection (not yet written) |
| rst1pass | `/teams/gcmosaic/rst1pass_overlap/catalogs/` | Per-image catalogs |

## Install

```bash
pip install "gcmosaic[catalog] @ git+https://github.com/Roman-Science-Collaboration/gcmosaic_commissioning"
```

The `catalog` extra installs LSDB, nested-pandas, astropy and matplotlib.

## Open the CrowdPhot catalog

Once the catalog is released:

```python
import lsdb
from gcmosaic import paths, schema

# Load only the columns you need: the full table has about 190 columns.
objects = lsdb.open_catalog(
    paths.catalog_path('crowdphot', must_exist=True),
    columns=['star_id', 'ra', 'dec', 'ruwe', 'mag_F146', 'mag_F213',
             'pass_F146', 'pass_F213'])

# A 30 arcsec cone, computed into a pandas DataFrame.
cone = objects.cone_search(ra=266.417, dec=-29.008, radius_arcsec=30).compute()

# Every column name, from the schema shipped with the package.
names = schema.column_names('crowdphot', 'objects')
```

LSDB reads lazily: nothing is loaded until `compute()`, and only the partitions that overlap the
search are read.
