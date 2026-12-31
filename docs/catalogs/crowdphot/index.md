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
3. **Corrections per image.** We correct the positions of saturated detections for telescope
   motion during the exposure, apply per-detector zero points, and remove detections on bad
   pixels, detector defects and the halos and spikes of bright stars (F062–F129 only).
4. **Alignment and stacking.** We split the sky into HEALPix order-10 pixels (3.4′). In each
   pixel we align the red-band images (F158, F184, F213) to one another with
   [FlyStar](https://github.com/MovingUniverseLab/flystar), put the other filters onto them,
   tie the result to Gaia DR3, and match each filter's detections across images. Pixel-phase and
   colour-dependent position corrections are iterated with the alignment
   ([Schema](schema.md)).
5. **Coverage.** For each star and filter we count the images that could have detected it,
   `n_cover`, from the detector footprints inset by 5 px, plus any image with a detection just
   outside that inset edge. Data quality (DQ) and bright-star masks do not reduce it.
6. **Zero points and error calibration.** Per-image photometric zero points come from stars
   common to many images. Reported errors are rescaled and given a floor, per filter and
   magnitude, so that constant stars scatter as their errors predict; saturated detections get
   their own terms. Means, flags and fit statistics use the calibrated errors; the lightcurve
   keeps the reported ones.
7. **Merging filters into stars.** The per-filter stacks are matched by position into stars. A
   star is kept if it passes the detection-fraction rule in at least 2 filters
   ([Selection](selection.md)).
8. **Astrometric fit and flags.** A straight line (position at a reference epoch plus proper
   motion) is fit to every detection in every filter. This gives `ra`, `dec`, the proper motion
   and `ruwe`. Each filter also gets a variability flag ([Quality flags](quality_flags.md)).
9. **HATS.** The rows are written as a HATS collection with a 2″ margin cache and an index on
   `star_id`.

## Astrometric frame

Each order-10 pixel has its own reference frame: the red-band images aligned to one another
and tied to Gaia DR3 with one 6-parameter map. CrowdPhot.jl's own per-image Gaia ties are only
the starting point. Neighbouring pixels agree to about 1.5 mas where they overlap. `edge_frame`
and `frame_group` flag stars whose frame was built differently ([Quality flags](quality_flags.md)).
This release uses no global solution across all images. The [changelog](../../changelog.md)
will say which frame each release uses.
