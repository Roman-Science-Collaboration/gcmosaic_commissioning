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

- every image with a detection of the star, whatever its data quality; plus
- every image whose footprint holds the star at least 5 px inside the detector edge, without a
  detection, and with no unusable DQ pixel within 2 px of the star's position.

An image without a detection whose DQ is bad at the star is left out (`n_masked_{band}`), so
masked pixels do not count against a star. So is an image in which the star sits inside a
bright-star mask (`n_masked_bright_{band}`); its detections there were removed. `n_cover_fp_{band}` counts all covering images,
ignoring DQ.

Where a filter has only 1–4 images, one detection is enough to pass. Over much of the mosaic,
the quality cut and the 2-filter rule therefore do most of the trimming.

## 3. At least 2 filters, or F146 alone

A star is kept if it passes in at least 2 filters (`n_bands_pass` ≥ 2), or if it passes in F146
alone. A star that passes in one other filter only, such as F213, is dropped. The catalog
therefore covers the area seen in F146 or in at least 2 filters.

F146-only stars are the rows with `n_bands_pass = 1`. They include faint stars too red for the
blue filters and too faint for F213. They also include more artifacts than the rest of the
catalog, because no second filter confirms them. A spike artifact repeats at the same position
in every image of a visit, and where F146 has only 1–4 images a single detection passes. To
leave them out, select `n_bands_pass >= 2`.

Once kept, a star carries every detection that
passed the quality cut, in every filter, including filters where it fails the detection-fraction
rule. Use `pass_{band}` to tell those filters apart.

## Tightening the selection

The catalog keeps the counts behind every rule, so you can select more strictly without a
rerun. For example, `n_det_F146 >= 2`, `frac_det_F146 >= 0.5`, `n_bands_pass >= 2` (no F146-only stars), or
`n_bands_pass >= 3`.
