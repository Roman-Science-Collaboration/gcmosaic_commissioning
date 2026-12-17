# Notebooks

Example notebooks live in the repository's
[`notebooks/`](https://github.com/Roman-Science-Collaboration/gcmosaic_commissioning/tree/main/notebooks)
directory, one directory per catalog. They will be rendered here once they exist.

Planned for the CrowdPhot catalog, written against the pilot catalog first:

1. **Loading the catalog:** open it with LSDB and read only the columns needed; cone and skycell
   searches; quality filters; a crossmatch with Gaia; how large each result is.
2. **Color-magnitude diagrams:** F146 vs F146 − F213 for a small region, and a Hess diagram over
   a large one, computed without loading the catalog into memory; how the quality flags change
   the diagram.
3. **Lightcurves and trajectories:** variable and constant stars from `var_{band}`; magnitude
   against time per filter; position offsets against time with the fitted proper motion.

The notebooks look for the catalog on the Nexus first, and otherwise use a small sample catalog
in the repository.
