# CrowdPhot Stacked Catalog

!!! warning "In production"
    This page describes the catalog as planned. We update it as the pipeline runs and is
    validated.

The CrowdPhot catalog has one row per star across the GC mosaic. Each row holds the star's
position and proper motion, its mean photometry in each filter, and a nested lightcurve with every
detection in every filter. It is a [HATS](https://hats.readthedocs.io) collection, opened with
[LSDB](https://docs.lsdb.io) (see [Access](../../access.md)).

## How it is made

1. **Per-image photometry.** [CrowdPhot.jl](https://github.com/crowdphot/CrowdPhot.jl) fits PSFs
   to every single-detector image (`photometry image`) and ties each image's astrometry to Gaia
   DR3.
2. **Per-exposure quality cut.** Each image's catalog keeps only detections that pass a cut on
   χ², crowding and significance ([Selection](selection.md)). Detections that fail are not
   stacked and do not appear in any lightcurve.
3. **Stacking per filter.** We split the sky into HEALPix order-10 pixels (3.4′). In each pixel
   we match each filter's detections across images with
   [FlyStar](https://github.com/MovingUniverseLab/flystar), in order-12 sub-tiles (52″).
4. **Coverage.** For each star and filter we count the images that could have detected it,
   `n_cover`. This uses the detector footprints and leaves out images whose data quality (DQ)
   mask is bad at the star's position and that have no detection there.
5. **Zero points and error calibration.** Per-image photometric zero points come from stars
   common to many images. Reported errors are rescaled, per filter and magnitude, so that
   constant stars scatter as their errors predict. Means, flags and fit statistics use the
   calibrated errors; the lightcurve keeps the reported ones.
6. **Merging filters into stars.** The per-filter stacks are matched by position into stars. A
   star is kept if it passes the detection-fraction rule in at least 2 filters, or in F146
   alone ([Selection](selection.md)).
7. **Astrometric fit and flags.** A straight line (position at a reference epoch plus proper
   motion) is fit to every detection in every filter. This gives `ra`, `dec`, the proper motion
   and `ruwe`. Each filter also gets a variability flag ([Quality flags](quality_flags.md)).
8. **HATS.** The rows are written as a HATS collection with a 2″ margin cache and an index on
   `star_id`.

## Astrometric frame

The first release uses each image's own Gaia DR3 tie (stage A). Frame errors common to all stars
in an image then move all their lightcurve positions together. This limits proper motions and
`ruwe`. A later release will use a global astrometric solution across all images from
CrowdPhot.jl `register` (stage B), and we recommend using trajectories and proper motions only
from that release. The [changelog](../../changelog.md) will say which frame each release uses.
