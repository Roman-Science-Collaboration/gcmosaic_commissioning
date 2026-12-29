# Selection

A detection enters the catalog only if it passes a per-exposure quality cut. A star enters only
if it is detected often enough, in enough filters.

## 1. Per-exposure quality cut

Each image's catalog keeps a detection if any of these holds:

- its CrowdPhot significance is > 150; or
- log₁₀ χ² < 2.5 − crowding; or
- χ² is NaN (the cores of saturated stars) and the fit used more than 3 pixels (`npix` > 3).

A detection with NaN χ² fitted on 3 pixels or fewer is always rejected, whatever its
significance. In our tests these were fits on almost no data, not saturated stars.

The cut removes most spurious detections: PSF residuals around bright stars and fits to
noise. It also removes some faint real detections, so the stacked catalog is shallower than one
built without it. Detections that fail the cut are in no lightcurve and count in no `n_det`.

## 2. Detection fraction per filter

In each filter, a star *passes* if it is detected in at least a quarter of the images that could
have detected it:

> `pass_{band}` = `frac_det_{band}` = `n_det_{band}` / `n_cover_{band}` ≥ 0.25

`n_cover_{band}` counts:

- every image whose footprint holds the star at least 5 px inside the detector edge; plus
- every image with a detection of the star although the star lies outside that inset footprint
  (detections within about 5 px of a detector edge).

Neither DQ nor the bright-star masks reduce `n_cover_{band}`. An image in which the star's
detection was removed (by the bright-star mask in F062–F129, or by the DQ rule in
[Quality flags](quality_flags.md)) still counts, so a star that sits inside a mask or on bad
pixels in most images can fail this test. `n_cover_fp_{band}` counts only the inset footprints
and equals `n_cover_{band}` except for stars near a detector edge. `n_masked_{band}` (images
without a kept detection that have an unusable pixel within 2 px of the star) and
`n_masked_bright_{band}` (images without a kept detection in which the star sits inside a mask)
are informational and do not enter the fraction.

Where a filter has only 1–4 images, one detection is enough to pass. Over much of the mosaic,
the quality cut and the 2-filter rule therefore do most of the trimming.

## 3. At least 2 filters

A star is kept if it passes in at least 2 filters (`n_bands_pass` ≥ 2). The catalog therefore
covers only the area seen in at least 2 filters. Once kept, a star carries every detection that
passed the quality cut, in every filter, including filters where it fails the detection-fraction
rule. Use `pass_{band}` to tell those filters apart.

## Tightening the selection

The catalog keeps the counts behind every rule, so you can select more strictly without a
rerun. For example, `n_det_F146 >= 2`, `frac_det_F146 >= 0.5`, or `n_bands_pass >= 3`.
