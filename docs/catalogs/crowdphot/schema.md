# Schema

The catalog is one HATS table, `objects`, with one row per star. Each row holds two kinds of
information:

- **Summary values** for the star: its position, proper motion, mean magnitude in each filter,
  counts and quality flags. These are ordinary columns (256 in all, with per-filter columns
  expanded).
- **Time series**: a nested column, `lightcurve`, with one entry for every detection of the star
  in every filter. Each entry records when the image was taken, where the star was measured and
  how bright it was. These are the records of position vs time and magnitude vs time
  ([Time series](#time-series-position-and-magnitude-vs-time) below).

The full definitions of every column are further down this page. They are generated from the
schema files in the `gcmosaic` package (`src/gcmosaic/schemas/crowdphot/`), which you can also
read from Python:

```python
from gcmosaic import schema

schema.column_names('crowdphot', 'objects')               # every column name
schema.column_names('crowdphot', 'objects', bands=['F146'])  # star-level + F146 columns
```

## Column overview

Per-filter columns carry the filter as a suffix, shown here as `{band}`: `mag_{band}` stands for
`mag_F062`, `mag_F087`, … `mag_F213`.

### `objects`: one row per star

| Group | Columns | Contents |
|---|---|---|
| Identification and position | `star_id`, `ra`, `dec`, `ra_err`, `dec_err`, `ref_epoch`, `_healpix_29`, `skycell`, `skycell_v1` | Star ID; position (deg) and its error (mas) at the reference epoch (MJD); sky cell |
| Detections and merge | `mjd_first`, `mjd_last`, `n_det_total`, `n_bands_pass`, `merge_ambiguous`, `single_sharp_bands`, `dist_neighbour`, `dist_bright`, `bright_flag`, `spike_ridge`, `edge_frame`, `frame_group` | Time span (MJD); detection and filter counts; distance to the nearest star and nearest bright star (arcsec); flags for merging, bright stars, spikes and the astrometric frame |
| Astrometric fit | `pmra`, `pmdec`, `pmra_err`, `pmdec_err`, `astrom_chi2`, `uwe`, `ruwe`, `color_corr_index`, `color_corr_index_err`, `color_corr_source`, `color_corr_flag` | Proper motion and its error (mas/yr); fit quality; the colour (mag) used for the colour-dependent position corrections |
| Per band: position | `ra_{band}`, `dec_{band}`, `ra_err_{band}`, `dec_err_{band}`, `mjd_{band}`, `dxi_color_corr_{band}`, `deta_color_corr_{band}`, `dxi_phase_corr_{band}`, `deta_phase_corr_{band}` | Mean position in one filter (deg) and its error (mas), its mean time (MJD), and the mean position corrections applied (mas) |
| Per band: photometry | `mag_{band}`, `mag_err_{band}`, `mag_std_{band}`, `mag_chi2_{band}`, `var_{band}`, `blend_flag_{band}` | Mean magnitude, its error and scatter (AB mag); χ² about the mean; variability and blend flags |
| Per band: detections and coverage | `n_det_{band}`, `n_cover_{band}`, `n_cover_fp_{band}`, `n_masked_{band}`, `n_masked_bright_{band}`, `n_dq_flagged_{band}`, `frac_det_{band}`, `pass_{band}` | Detections and images covering the star; the detection fraction and whether the filter passes |
| Per band: fit quality | `med_chisq_{band}`, `med_crowding_{band}`, `med_sharpness_{band}`, `med_signif_{band}`, `med_spread_model_{band}` | Medians over the filter's detections of CrowdPhot's fit statistics |
| Time series | `lightcurve` | Nested: one entry per detection (next table) |

### `lightcurve`: one entry per detection

| Group | Fields | Contents |
|---|---|---|
| Exposure | `exposure_id`, `band`, `mjd` | Which image, which filter, and when (exposure mid-time, MJD) |
| Position | `dxi`, `deta`, `dxi_err`, `deta_err`, `dxi_deta_corr`, `dxi_color_corr`, `deta_color_corr`, `dxi_phase_corr`, `deta_phase_corr` | Offset of this detection from the star's `ra`, `dec` toward east and north (mas), its reported error and error correlation, and the position corrections already applied (mas) |
| Photometry | `mag`, `mag_err`, `mag_inst` | Magnitude with the image's zero point applied and its reported error (AB mag); instrumental magnitude |
| Detector and fit | `x`, `y`, `chisq`, `crowding`, `sharpness`, `significance`, `spread_model`, `spread_model_err` | Detector position (pix) and CrowdPhot's fit statistics |
| Data quality | `npix`, `npix_frac`, `dq_or_r2`, `n_masked_r2` | Good pixels in the fit and the data-quality bits near the detection |

## Time series: position and magnitude vs time

Each star's `lightcurve` holds every detection that passed the per-exposure quality cut, in
every filter, sorted by time. It includes filters in which the star fails the
detection-fraction rule. Detections removed before matching (bad pixels, detector defects,
bright-star masks in F062–F129) are not in it.

- **Time** is `mjd`, the exposure mid-time. `band` gives the filter of each entry, so one
  lightcurve mixes all filters; select a filter before plotting.
- **Magnitude vs time** is `mag` against `mjd`. `mag` has the image's zero point applied, so it
  is on the same AB scale as `mag_{band}`.
- **Position vs time** is (`dxi`, `deta`) against `mjd`. These are offsets in mas, toward east
  and north, from the star's catalog position `ra`, `dec` at `ref_epoch`. A star with a proper
  motion therefore traces a line through the origin:
  (`dxi`, `deta`) ≈ (`pmra`, `pmdec`) × (`mjd` − `ref_epoch`) / 365.25. To turn the offsets into
  RA and Dec, use the function under [Lightcurve positions](#lightcurve-positions) below.
- **Corrections already applied.** The offsets include the colour-dependent and pixel-phase
  corrections (recorded in `dxi_color_corr`, `dxi_phase_corr` and their `deta_` pairs) and, for
  saturated detections, the bright-star position correction.
- **Errors** `mag_err`, `dxi_err` and `deta_err` are as CrowdPhot reported them. They are
  usually too small, by a large factor for bright and saturated stars. The `objects` columns use
  calibrated errors.
- **Quality.** `dq_or_r2`, `n_masked_r2` and `npix_frac` mark detections on flagged or missing
  pixels ([Quality flags](quality_flags.md)).

With [LSDB](https://docs.lsdb.io), each star's `lightcurve` is a small pandas table:

```python
import lsdb
from gcmosaic import paths

stars = lsdb.open_catalog(
    paths.catalog_path('crowdphot', must_exist=True),
    columns=['star_id', 'ra', 'dec', 'ref_epoch', 'pmra', 'pmdec', 'lightcurve'])
cone = stars.cone_search(ra=266.417, dec=-29.008, radius_arcsec=5).compute()

# One star's detections: a pandas DataFrame, one row per detection.
lc = cone['lightcurve'].iloc[0]

# Magnitude vs time in F146.
f146 = lc[lc['band'] == 'F146']
t, mag, mag_err = f146['mjd'], f146['mag'], f146['mag_err']

# Position vs time (offsets in mas from the star's ra, dec), all filters.
t, dxi, deta = lc['mjd'], lc['dxi'], lc['deta']

# All detections of all stars in the cone as one flat table, indexed by star.
flat = cone['lightcurve'].nest.to_flat()
```

## Conventions

- **Per-band columns** carry the filter as a suffix: `mag_F146`, `n_det_F213`. Below they are
  shown once, as `mag_{band}`, and the full list of names is under each table. The filters are
  F062, F087, F106, F129, F146, F158, F184 and F213.
- **Star position vs band positions.** `ra`, `dec` are the star's position at `ref_epoch` from
  the straight-line fit to all filters. A star whose detections span less than 1 d gets no proper
  motion: its `ra`, `dec` are the weighted mean position, at its own mean time `ref_epoch`. `ra_{band}`, `dec_{band}` are the plain weighted means of
  one filter's detections, at that filter's mean time `mjd_{band}`.
- **Colour-dependent position corrections.** CrowdPhot fits each filter with one PSF, so a
  star's measured position shifts with its colour by an amount that differs between filters.
  The red bands F158, F184 and F213 agree closely with one another and define the frame. Before
  the astrometric fit we correct every detection in F062, F087, F106, F129 and F146 onto the
  star's mean position in the red bands. Each band's correction is a smooth function of the
  star's colour `mag_F146 − mag_F213` plus a smaller term that varies over the detector. The red
  bands get small corrections of their own that sum to zero for each star, so the red mean does
  not move. Every value comes from at least 30 reference stars. For stars without both F146 and
  F213, the colour is predicted from their other bands (`color_corr_source` = 1), with its error
  in `color_corr_index_err`. Order-10 pixels without F146 images have no colour model and get no
  colour correction (`color_corr_flag` = 5). Each detection records the correction it received
  (`dxi_color_corr`, `deta_color_corr`), and each band its weighted mean, so the corrections
  can be backed out. Removing them changes the detections, so `ra`, `dec` and the proper motion
  then have to be refit.
- **Bright-star position correction.** A saturated star's position comes from the first reads of
  an exposure only, so telescope motion during the exposure shifts it relative to fainter stars.
  Before alignment we correct the positions of detections with the SATURATED bit in `dq_or_r2`.
  The correction is one translation, rotation and scale per exposure, multiplied by a curve that
  rises with the star's brightness (one curve per filter and read pattern). We measure it from
  bright Gaia DR3 stars against unsaturated stars; in F146 the comparison uses unsaturated stars
  of the same colour. The corrected positions are in `ra`, `dec` and the lightcurve; the
  uncorrected ones are not stored.
- **Reference frame.** In each order-10 pixel we align the F158, F184 and F213 images to one
  another, put the other filters onto them, and tie the result to Gaia DR3 with one 6-parameter
  map (offset, rotation, scale and two shear terms). `edge_frame` records how a pixel's frame was
  built, and `frame_group` marks stars with detections from images that could not join the main
  frame and were tied to Gaia separately ([Quality flags](quality_flags.md)).
- **Pixel-phase correction.** The PSF is undersampled, so a fitted position is biased by an
  amount that depends on where the star falls within its pixel. In F146 this bias reaches a few
  mas (median correction about 2 mas); in F087 it is smaller (median about 0.3 mas). We remove
  it in these two bands with an empirical table in (x mod 1, y mod 1) before the colour
  corrections and the astrometric fit; the other six bands get no phase correction. Each detection records the correction it received
  (`dxi_phase_corr`, `deta_phase_corr`; 0 in bands without one), and each band its weighted mean.
- **Errors in RA** are on the sky: `ra_err` already includes cos δ, as `pmra` is μ_α cos δ (as in
  Gaia).
- **Times** are MJD (d).
- **Magnitudes** are AB, with each image's zero point applied, except `mag_inst` in the
  lightcurve.
- **Calibrated vs reported errors.** Columns of `objects` use calibrated errors. Lightcurve
  entries keep the errors CrowdPhot.jl reported. We calibrate an error σ as
  σ² = (k σ_reported)² + s², with the factor k and the floor s chosen so that the detections of
  each star scatter as their errors predict. Position terms are fit per filter and 0.5 mag bin.
  Magnitude terms are fit per filter, with separate, larger terms per 0.5 mag bin and read
  pattern for SATURATED detections. Where a pixel has too few stars for its own fit, we use
  terms measured over many pixels (separate sets for pixels with and without F146).

## objects

<!-- schema-table: crowdphot/objects -->

<!-- schema-columns: crowdphot/objects -->

## lightcurve

<!-- schema-table: crowdphot/lightcurve -->

### Lightcurve positions

Each detection's position is a gnomonic (tangent-plane) offset (`dxi` toward east, `deta`
toward north, in mas) from the star's catalog `ra`, `dec`. To get the detection's RA, Dec:

```python
import numpy as np

def offsets_to_radec(ra0, dec0, dxi, deta):
    """Inverse gnomonic projection. ra0, dec0 in deg; dxi, deta in mas."""
    # Offsets in radians, and the tangent point.
    xi = np.radians(np.asarray(dxi) / 3.6e6)
    eta = np.radians(np.asarray(deta) / 3.6e6)
    a0, d0 = np.radians(ra0), np.radians(dec0)

    # Standard inverse gnomonic projection.
    denom = np.cos(d0) - eta * np.sin(d0)
    ra = a0 + np.arctan2(xi, denom)
    dec = np.arctan2(np.sin(d0) + eta * np.cos(d0), np.hypot(xi, denom))

    return np.degrees(ra) % 360, np.degrees(dec)
```

A moving star's offsets trace its trajectory about its `ref_epoch` position:
(`dxi`, `deta`) ≈ (`pmra`, `pmdec`) × (`mjd` − `ref_epoch`) / 365.25.
