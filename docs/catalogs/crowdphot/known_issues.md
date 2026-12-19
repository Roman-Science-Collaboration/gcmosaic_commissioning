# Known Issues

!!! note
    This list grows as we validate the catalog.

## Fragmented stars

Stacking matches each image's detections to within a few tens of mas. When a star's measured
position scatters more than that (faint stars, crowded fields, the wide F213 PSF), its
detections can split into two or more rows. These rows sit tens of mas apart and never share an
image. Each fragment holds only part of the detections, so it may fail the detection-fraction
rule and drop out. Merging fragments is under study. A rule based only on "close and never in the
same image" also merges real neighbours whose fits trade places, so we are adding magnitude
agreement.

## Blends

In some images a PSF fit absorbs an unfitted neighbour, which makes the detection brighter and
shifts it toward the neighbour. These detections stay in the star's lightcurve and raise its
`mag_chi2_{band}` and `ruwe`.

## Artifacts near bright and saturated stars

PSF mismatch leaves residuals around bright stars that can be fit as faint sources. The
per-exposure quality cut removes most of them, and the rest seldom pass the detection-fraction
rule in 2 filters. F146-only stars (`n_bands_pass = 1`) have no second filter to confirm them,
so artifacts are more common among them, especially along diffraction spikes, which repeat at
the same position in every image of a visit. Detections inside the bright-star masks (halos and
spikes) are removed before matching ([Quality flags](quality_flags.md)); artifacts beyond the
masks can remain. Saturated pixels are not masked in the photometry, so the cores of saturated
stars are fit. Their detections carry the SATURATED bit in `dq_or_r3`.

## Variability flag

`var_{band}` flags more stars than are truly variable. Blends are the main cause: a neighbour
fitted separately in some images and absorbed in others splits a star's magnitudes into two
levels, typically a few tenths of a magnitude apart. Stars with a close neighbour are flagged
far more often than isolated ones. The magnitude errors are also calibrated with one correction
per filter, which overestimates the errors of some stars and underestimates those of others,
depending on brightness. Check a flagged star's lightcurve, `ruwe` and nearby stars before
trusting the flag.

## Astrometric frame (first release)

Each image is tied to Gaia DR3 on its own. Frame errors common to an image's stars move them
together in the lightcurves. They limit the proper motions and raise `ruwe`. A global solution
will replace these ties in a later release.
