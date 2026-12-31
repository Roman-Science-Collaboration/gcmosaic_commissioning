# Changelog

## Unreleased

- 2026-12-16: repository created. First draft of the CrowdPhot catalog schema
  (`schema_version` draft-2026-12-16). No catalog released yet.
- 2026-12-17: schema adds CrowdPhot's `spread_model` and `spread_model_err` to the lightcurve,
  and `med_spread_model_{band}` to `objects`.
- 2026-12-17: the per-exposure quality cut keeps a detection with NaN χ² only if its fit used
  more than 3 pixels. Stars whose detections span less than 1 d get no proper motion: their
  `ra`, `dec` are the weighted mean position at their own mean time, which becomes `ref_epoch`.
  The variability flag is documented under known issues.
- 2026-12-17: colour-dependent position corrections of F062–F146 onto the red bands (F158,
  F184, F213). `objects` gets `color_corr_index`, `color_corr_index_err`,
  `color_corr_source`, `color_corr_flag` and per band `dxi_color_corr_{band}`,
  `deta_color_corr_{band}`; the lightcurve gets `dxi_color_corr`, `deta_color_corr`.
- 2026-12-18: pixel-phase correction recorded per detection (`dxi_phase_corr`,
  `deta_phase_corr`) and per band (`dxi_phase_corr_{band}`, `deta_phase_corr_{band}`).
- 2026-12-18: a star that passes the detection-fraction rule in F146 alone is kept
  (`n_bands_pass = 1`). Other single-filter stars are still dropped.
- 2026-12-18: bright-star masks (halo and diffraction spikes) per exposure, in the detector
  frame. Detections inside them are removed before matching. `objects` gets `dist_bright`,
  `bright_flag` and per band `n_masked_bright_{band}`; `n_cover_{band}` leaves out masked
  exposures.
- 2026-12-21: the F146-alone exception is withdrawn; every kept star passes in at least 2
  filters. Against JWST only about a third of F146-only stars were real.
- 2026-12-21: the DQ indicators use a 2 px radius, as the coverage count does: `dq_or_r3` and
  `n_masked_r3` become `dq_or_r2` and `n_masked_r2`. `dist_bright` counts only bright stars whose
  own mask reaches the star (NaN otherwise). `ruwe` is normalised on clean stars only; a known
  issue notes its excess.
- 2026-12-28: `objects` gets `spike_ridge`, a flag for possible artefacts on the unmasked
  diffraction spikes of stars saturated in F062 or F087 but not masked in F129–F213. No star is
  removed.
- 2026-12-28: the bright-star mask removes detections only in F062, F087, F106 and F129; F146,
  F158, F184 and F213 are not masked (against JWST, most sources it removed there were real).
  `bright_flag` and `dist_bright` still use the shapes of all 8 bands; `n_masked_bright_{band}`
  is 0 in F146–F213. Saturated areas that recur on the same detector pixels at different
  pointings are treated as detector defects and get no mask. `spike_ridge` searches to each
  spike's own length where it exceeds 120 px.
- 2026-12-28: `objects` gets columns the stacking already wrote: `blend_flag_{band}`,
  `dist_neighbour` and `single_sharp_bands` (uint8, a new schema dtype).
- 2026-12-28: documentation fix: `n_cover_{band}` is the inset-footprint count plus edge
  detections; DQ and masks never reduced it. `n_masked_{band}` and `n_masked_bright_{band}` are
  informational. The detection-level DQ removal (HOT, or DO_NOT_USE without SATURATED, within
  1 px) is now described.
- 2026-12-28: documentation fix: the pixel-phase correction is applied in F087 as well as
  F146 (`dxi_phase_corr`, `deta_phase_corr` are non-zero in both). The `spike_ridge` artefact
  fraction in the test pixels is 10–74 % (57 % overall) with the final settings.
- 2026-12-30: positions of saturated detections are corrected for telescope motion during the
  exposure (one translation, rotation and scale per exposure, scaled by a brightness curve per
  filter and read pattern; colour-matched in F146). No new column.
- 2026-12-30: each order-10 pixel's frame is built from the red-band images and tied to Gaia
  DR3 with one 6-parameter map. `objects` gets `edge_frame` (frames from 2 red images at the
  mosaic edges and in thinly covered pixels) and `frame_group` (images that cannot join the main
  frame are aligned and tied to Gaia as separate groups).
- 2026-12-30: `color_corr_flag` bit 4: no colour model in the pixel. Pixels without F146 get no
  colour correction (value 5). The red bands F158, F184 and F213 get small colour corrections
  that sum to zero for each star.
- 2026-12-30: error calibration per 0.5 mag bin for positions in all filters, with separate,
  larger magnitude terms for saturated detections; pixels with too few stars use terms pooled
  over many pixels. Known issues added: crowding and the variability flag, saturated-star
  photometry, position errors, pixels without F146.
- 2026-12-30: the schema page gets a column overview of `objects` and `lightcurve` and a section
  on the time series (position and magnitude vs time), with an LSDB example.
- 2026-12-30: known issue: three small edge pixels (7389805, 7379149, 7379637) are left out of
  the catalog because they have too few detections to align.
