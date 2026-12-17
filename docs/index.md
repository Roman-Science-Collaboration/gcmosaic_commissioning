# Roman Galactic Center Mosaic Catalogs

!!! warning "Draft"
    The catalogs described here are in production. Schemas, selection and file locations may
    change until the first release, which [the changelog](changelog.md) will announce.

The Roman Wide Field Instrument has imaged the Galactic Center (GC) region in 8 filters (F062,
F087, F106, F129, F146, F158, F184, F213), in about 15,000 single-detector images over up to
about 11.5 deg². This site documents the star catalogs we build from those images, and how to
use them.

## Catalogs

| Catalog | Method | Format | Status |
|---|---|---|---|
| [CrowdPhot](catalogs/crowdphot/index.md) | PSF photometry of each image with CrowdPhot.jl, stacked across images | HATS collection (LSDB), with a lightcurve per star | In production |
| [rst1pass](catalogs/rst1pass/index.md) | rst1pass photometry of each image | Per-image catalogs | Documentation to come |

## What is here

- **Catalog pages:** how each catalog is made, its [schema](catalogs/crowdphot/schema.md), the
  [selection](catalogs/crowdphot/selection.md), [quality flags](catalogs/crowdphot/quality_flags.md)
  and [known issues](catalogs/crowdphot/known_issues.md).
- **[Access](access.md):** where the catalogs live on the Roman Research Nexus, and how to open
  them.
- **[Skycells](skycells.md):** how the catalogs' skycell names relate to the names in MAST file
  names.
- **[Notebooks](notebooks.md):** loading a catalog, making a color-magnitude diagram, and
  plotting lightcurves.
- **The `gcmosaic` Python package**, from the
  [repository](https://github.com/Roman-Science-Collaboration/gcmosaic_commissioning).
