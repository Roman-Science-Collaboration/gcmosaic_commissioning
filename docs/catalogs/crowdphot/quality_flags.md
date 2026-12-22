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

In the first release (stage A frame; see the [catalog page](index.md)), image-to-image frame
errors raise every star's `ruwe` together.

## Photometry: `var_{band}`, `mag_chi2_{band}`, `mag_err_{band}` vs `mag_std_{band}`

- `mag_err_{band}` is the error of the mean magnitude, from calibrated errors. It shrinks as
  1/√`n_det_{band}`.
- `mag_std_{band}` is the observed scatter of the detections. It does not shrink with more data.
- `mag_chi2_{band}` is the reduced χ² of the detections about their mean.

`var_{band}` = 1 marks a star whose χ² is significant at ≥ 5σ (one-sided p ≤ 2.87 × 10⁻⁷) with at
least 5 detections in that filter. It is 0 if the test was run and failed, and −1 if there were
fewer than 5 detections. A single bad detection can set the flag, so check flagged stars'
lightcurves against the DQ columns below.

## Data quality under a detection

CrowdPhot.jl leaves masked pixels out of its fits, so a detection on masked pixels can have a
normal χ² while its fit rests on fewer pixels. Each lightcurve entry carries:

| Field | Meaning |
|---|---|
| `npix` (pix), `npix_frac` | Good pixels in the fit box, and that over the star's median in this filter. Low values mean lost pixels. |
| `n_masked_r2` (pix) | Unusable pixels within 2 px of the detection. |
| `dq_or_r2` | Bitwise OR of all DQ bits within 2 px, including bits the photometry does not mask, such as SATURATED. |

In `objects`, `n_dq_flagged_{band}` counts a filter's detections with `n_masked_r2` > 0 or the
SATURATED bit set.

## Bright stars and diffraction spikes: `bright_flag`, `dist_bright`

Bright stars leave halos and diffraction spikes that the photometry can fit as faint sources. In
every exposure, each bright star gets a mask in the detector's pixel frame: a disk for the halo
and four or more spike rectangles, scaled with the star's brightness and the filter. Spikes are
fixed to the telescope, so the mask turns with the detector, not with the sky. Detections inside
a mask are removed before the exposures are matched, so they are in no lightcurve and no count.

| Column | Meaning |
|---|---|
| `bright_flag` | Bits: 1 inside a halo, 2 on a spike, in at least one covering exposure; 4 the star is itself a bright star with a mask. |
| `dist_bright` (arcsec) | Distance to the nearest bright star whose own mask (halo radius or spike length) reaches the star; NaN if none does. |
| `n_masked_bright_{band}` | Covering exposures in which the star sat inside a mask; these are left out of `n_cover_{band}`. |

A star with `bright_flag` set has lost detections to the mask, so its `n_det_{band}` and
lightcurve come from the exposures where it sat outside the mask. A real star much brighter than
the spike or halo at its position is kept.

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
