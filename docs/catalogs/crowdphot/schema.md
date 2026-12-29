# Schema

The catalog is one HATS table, `objects`, with one row per star. Each row has a nested column,
`lightcurve`, with one entry per detection. The tables below are generated from the schema files
in the `gcmosaic` package (`src/gcmosaic/schemas/crowdphot/`), which you can also read from
Python:

```python
from gcmosaic import schema

schema.column_names('crowdphot', 'objects')               # every column name
schema.column_names('crowdphot', 'objects', bands=['F146'])  # star-level + F146 columns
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
  The red bands F158, F184 and F213 agree with one another and define the frame. Before the
  astrometric fit we correct every detection in F062, F087, F106, F129 and F146 onto the star's
  mean position in the red bands. Each band's correction is a smooth function of the star's colour
  `mag_F146 − mag_F213` plus a smaller term that varies over the detector. Every value comes from
  at least 30 reference stars. For stars
  without both F146 and F213, the colour is predicted from their other bands
  (`color_corr_source` = 1), with its error in `color_corr_index_err`. Each detection records
  the correction it received (`dxi_color_corr`, `deta_color_corr`; 0 in the red bands), and
  each band its weighted mean, so the corrections can be backed out. Removing them changes the
  detections, so `ra`, `dec` and the proper motion then have to be refit.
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
  entries keep the errors CrowdPhot.jl reported.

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
