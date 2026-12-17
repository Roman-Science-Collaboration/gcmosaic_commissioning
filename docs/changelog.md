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
