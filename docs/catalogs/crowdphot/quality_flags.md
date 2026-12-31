# Quality Flags

!!! note
    Recommended cuts will be added after validation. Until then this page explains what each
    flag measures.

## Astrometry: `ruwe`

We fit a straight line to all of a star's detections in all filters: a position at `ref_epoch`
plus a proper motion. With calibrated errors, the unit-weight error is

> `uwe` = sqrt(`astrom_chi2` / (2 `n_det_total` − 4)),

defined for at least 3 detections. A star whose detections span less than 1 d gets no proper
motion (`pmra`, `pmdec` are NaN). Its χ² is about the weighted mean position, on
2 `n_det_total` − 2 degrees of freedom. `ruwe` divides `uwe` by a reference value measured on clean stars
only (isolated, unsaturated, not variable, no `bright_flag`, not `merge_ambiguous`) and applies
it to every star, so stars that are not clean keep their excess. This follows Gaia's RUWE. A well-behaved single star has `ruwe` ≈ 1. High values flag:

- blends and unresolved binaries, including blends whose components differ in color, which shift
  the position from filter to filter;
- fits pulled by neighbours or artifacts;
- detections of two different stars merged into one row;
- saturated stars, nearly all of which have `ruwe` > 1.4.

With calibrated position errors, saturated stars now have `ruwe` near that of fainter stars
(about 18 % above 1.4 in the test pixels). About a quarter of all stars still have `ruwe` > 1.4
([Known issues](known_issues.md)).

## Astrometric frame: `edge_frame`, `frame_group`

In each order-10 pixel we build one reference frame from the red-band images (F158, F184,
F213), put the other filters onto it, and tie it to Gaia DR3 ([Schema](schema.md)). Two flags
record where this recipe had to change.

`edge_frame` is the same for every star of a pixel. It is 0 for the normal frame, built from
stars seen in at least 3 red-band images. At the mosaic edges and in a few thinly covered pixels
there are too few red images, so we build the frame from F184 and F213 with stars seen in at
least 2 images. Then 1 means the usual 6-parameter Gaia tie, 2 a shift-only tie (fewer than 20
Gaia stars), and 3 no Gaia tie. These frames rest on 2 images, so one poor image cannot be
outvoted.

`frame_group` is set per star. Some images share no stars with the pixel's main frame, usually
because their detectors do not overlap it inside the pixel. We align these images among
themselves as a separate group and tie that group to Gaia on its own.

| Bit | Meaning |
|---|---|
| 1 | Some detections come from a separate group with a 6-parameter Gaia tie. |
| 2 | Some detections come from a separate group with a shift-only Gaia tie (fewer than 20 Gaia stars). |
| 4 | Some detections come from an image with no frame or Gaia tie. |
| 8 | The star also has detections in the main frame. |

A star with bit 8 and bit 1 or 2 averages positions from frames that are tied to Gaia
independently, so its mean position and proper motion can carry an offset between them. Use
`frame_group == 0` for the most uniform astrometry.

## Photometry: `var_{band}`, `mag_chi2_{band}`, `mag_err_{band}` vs `mag_std_{band}`

- `mag_err_{band}` is the error of the mean magnitude, from calibrated errors. It shrinks as
  1/√`n_det_{band}`.
- `mag_std_{band}` is the observed scatter of the detections. It does not shrink with more data.
- `mag_chi2_{band}` is the reduced χ² of the detections about their mean.

`var_{band}` = 1 marks a star whose χ² is significant at ≥ 5σ (one-sided p ≤ 2.87 × 10⁻⁷) with at
least 5 detections in that filter. It is 0 if the test was run and failed, and −1 if there were
fewer than 5 detections. A single bad detection can set the flag, so check flagged stars'
lightcurves against the DQ columns below. Saturated detections get larger calibrated errors
than unsaturated ones, because their magnitudes scatter more between exposures. Crowding causes
most F146 variability flags among stars below saturation, so select on `dist_neighbour`,
`med_crowding_{band}` and `blend_flag_{band}` before using `var_{band}`
([Known issues](known_issues.md)).

### Blends: `blend_flag_{band}`, `dist_neighbour`

Two stars closer than about 1.5 FWHM can be fit as one source in some exposures and as two in
others, which makes a constant star look variable. `blend_flag_{band}` marks this, with
r = 1.5 × the band's nominal FWHM (0.16″ in F146, 0.25″ in F213):

| Bit | Meaning |
|---|---|
| 1 | A kept neighbour lies within r. |
| 2 | The magnitudes are bimodal: two groups split by ≥ 5 `mag_err` and ≥ 3 × the scatter within each group (at least 5 detections). |
| 4 | The star is brighter, or shifted toward the neighbour, in exposures where the neighbour is not detected (\|t\| ≥ 3). |
| 8 | The star and the neighbour are detected alternately. |

A star with `var_{band}` = 1, bit 1 and bit 2 or 4 is a blend candidate. In the test pixels about
a fifth of the F146 variables (16 % in F213) are such candidates, against 1–2 % of the constant
stars. Bit 8 is as common among constant stars as among variables, so it is not used for the
candidate test. `dist_neighbour` (arcsec) is the distance to the nearest other kept star.

### Single sharp detections: `single_sharp_bands`

Bit i of `single_sharp_bands` (F062 = bit 0 … F213 = bit 7) is set when the star has exactly one
detection in that band and its sharpness is above 1.2. Such detections are often cosmic rays or
hot pixels, so a star whose passing bands rest on them deserves caution.

## Data quality under a detection

CrowdPhot.jl leaves masked pixels out of its fits, so a detection on masked pixels can have a
normal χ² while its fit rests on fewer pixels. Each lightcurve entry carries:

| Field | Meaning |
|---|---|
| `npix` (pix), `npix_frac` | Good pixels in the fit box, and that over the star's median in this filter. Low values mean lost pixels. |
| `n_masked_r2` (pix) | Unusable pixels within 2 px of the detection. |
| `dq_or_r2` | Bitwise OR of all DQ bits within 2 px, including bits the photometry does not mask, such as SATURATED. |

A detection with a HOT pixel, or a DO_NOT_USE pixel without SATURATED, within 1 px is removed
before matching; no column counts these removals. In `objects`, `n_dq_flagged_{band}` counts a
filter's kept detections with `n_masked_r2` > 0 or the SATURATED bit set.

## Bright stars and diffraction spikes: `bright_flag`, `dist_bright`, `spike_ridge`

Bright stars leave halos and diffraction spikes that the photometry can fit as faint sources. In
every exposure, each bright star gets a shape in the detector's pixel frame: a disk for the halo
and four or more spike rectangles, scaled with the star's brightness and the filter (F213 shapes
have no spikes). Spikes are fixed to the telescope, so the shape turns with the detector, not
with the sky. Saturated areas that recur on the same detector pixels at pointings more than 30″
apart are detector defects, not stars, and get no shape.

In F062, F087, F106 and F129 the shapes are masks: detections inside them are removed before the
exposures are matched, so they are in no lightcurve and no count, unless the source is much
brighter than the halo or spike at its position. F146, F158, F184 and F213 are not masked.
Against JWST, most of the sources a mask removed in those bands were real stars, and removing
them cost about 5 points of bright-star completeness in F146 (14–16 points within 1″ of a
saturated star) without improving purity.

| Column | Meaning |
|---|---|
| `bright_flag` | Bits, from the shapes of all 8 bands, set if true in at least one covering exposure: 1 inside a halo, 2 on a spike, 4 within 2 px of a shape centre (normally the star is itself a bright star). Shapes alone decide, so a star can be flagged although nothing was removed. |
| `dist_bright` (arcsec) | Distance to the nearest bright star whose own shape (halo radius or spike length) reaches the star, its own centre skipped; NaN if none does. |
| `n_masked_bright_{band}` | F062–F129: covering exposures without a kept detection in which the star sits inside a mask. Always 0 in F146–F213. Informational; it does not enter `n_cover_{band}`. |

Exposures with fewer than 50 detections of kept stars in the pixel are skipped for all three
columns. In F062–F129 a star with `bright_flag` set may have lost detections to the mask, so its
`n_det_{band}` and lightcurve come from the exposures where it sat outside the mask.

### Unmasked spikes: `spike_ridge`

Some bright stars are saturated in F062 and F087 but too faint in F129 to reach the
saturated-area threshold for a spike mask there, and F146–F213 are not masked at all. Their
spikes are therefore unmasked in F129–F213, and the photometry fits sources along them.
`spike_ridge` marks stars that may be such artefacts. No star is removed.

A bright blue star is a saturated area of at least 30 px in an F062 or F087 image. In each F129,
F146, F158, F184 and F213 exposure, every saturated area within 0.3″ of a bright blue star that
has no spike mask of its own gets a spike zone. Saturated areas must be at least 10 px in F129
and 31.6 px in the other bands, and areas within 10 px of a larger one are dropped. The zone covers
points within 1.5 px of any of the 12 spike axes (detector frame), from sqrt(A_sat / π) + 4 px out
to 120 px from the centroid, or to the spike length of the mask shape for that saturated area
where that is longer. A star is flagged when it passes in at most 2 bands
(`n_bands_pass ≤ 2`) and at least half of its lightcurve detections, over all bands, lie in a
spike zone.

The same test with axes midway between the spikes gives the chance rate. In the 13 test pixels,
artefacts (flagged minus control) make up 10–74 % of the flagged stars (57 % overall), so
many flagged stars are real. Against JWST, 52–77 % of flagged stars are real, against 74–89 % of
the rest. Use `spike_ridge = False` to select clean samples, not as proof that a star is an
artefact.

## Extent: `spread_model`

CrowdPhot's `spread_model` compares a source's profile with the PSF: 0 for a point source, above
0 for an extended one. Each lightcurve entry carries it with its error (`spread_model_err`), and
`med_spread_model_{band}` is the median over a filter's detections.

CrowdPhot can also measure the unresolved background structure in crowded fields
(`bkg_struct`, `bkg_flag`) when its background covariance is on. The per-image photometry behind
this catalog ran without it, so those columns are not in this catalog. They are planned for a
later catalog from CrowdPhot's joint photometry, where the correction is designed to run.

## Merging: `merge_ambiguous`

True if, when the filters were merged into stars, some filter had more than one candidate within
the merge radius. These stars' colors may mix two sources.
