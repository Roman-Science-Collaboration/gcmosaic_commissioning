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
rule in 2 filters. In F062–F129, detections inside the bright-star masks (halos and spikes) are
removed before matching ([Quality flags](quality_flags.md)). F146–F213 are not masked, because
against JWST most masked sources there were real stars; artifacts along spikes can remain, and
`spike_ridge` marks the likeliest ones. Saturated
pixels are not masked in the photometry, so the cores of saturated
stars are fit. Their detections carry the SATURATED bit in `dq_or_r2`.

## Variability flag

`var_{band}` flags more stars than are truly variable. Blends are the main cause: a neighbour
fitted separately in some images and absorbed in others splits a star's magnitudes into two
levels, typically a few tenths of a magnitude apart. In three test pixels, 10.5 % of F146 stars
1–4 mag fainter than the saturation limit are flagged. Of these, 97 % have a neighbour within
0.21″ or `med_crowding_F146` ≥ 0.16, while only 1.6 % of isolated, uncrowded stars are flagged.
Select on `dist_neighbour`, `med_crowding_{band}`, `blend_flag_{band}` and `bright_flag` before
using `var_{band}`, and check a flagged star's lightcurve.

The magnitude errors of bright unsaturated stars in F087, F146 and F213 are somewhat too large
where a pixel has its own error fit (χ² about 0.2–0.6 at 1–3 mag below saturation), so small
variability is missed there. In pixels without F146 images few stars have 5 detections in a
filter, so `var_{band}` is mostly −1 (in the 17 tested pixels, all of them).

## `ruwe` runs high

On the WFI14 test pixel, about 17 % of clean stars (isolated, unsaturated, not variable) have
`ruwe` > 1.4, against about 11 % in an earlier processing with a simpler alignment. The excess is
largest at F146 17–21 AB mag. Its cause is under investigation. Nearly all saturated stars have
`ruwe` > 1.4. Until this is resolved, treat `ruwe` as a relative ranking rather than a calibrated
test. With the calibrated position errors, about 18 % of saturated stars and 26 % of all stars
in the test pixels have `ruwe` > 1.4.

## Position errors

The calibrated position errors `ra_err` and `dec_err` are about 12–18 % smaller than the
scatter between positions measured from two halves of a star's images (14 test pixels with
F146).

## Astrometric frame

Each order-10 pixel has its own frame, tied to Gaia DR3. Neighbouring pixels agree to about
1.5 mas (median) where they overlap. At the mosaic edges a pixel's frame rests on 2 red-band
images (`edge_frame` > 0), so a poor image cannot be outvoted. Image groups tied to Gaia on
their own (`frame_group` > 0) can be offset from the main frame by a few mas, and more where
their Gaia stars are few. Frame errors common to an image's stars move them together in the
lightcurves, which limits the proper motions and raises `ruwe`.

## Saturated stars

Saturated stars are measured too faint. Against JWST in one test pixel the offset grows with
brightness, from about 0.02–0.1 mag just past saturation to 0.15–0.2 mag for the brightest
stars, depending on the filter. The offset also differs between exposures and between read
patterns. We do not correct it in this release. Instead the magnitude errors of saturated
detections are enlarged, so they carry less weight. Saturated positions are corrected for the
shift caused by telescope motion during the exposure ([Schema](schema.md)); after correction they
still differ from fainter stars by a few mas.

## Pixels without F146

Most of the mosaic has no F146 images. There the positions get no colour correction
(`color_corr_flag` = 5), so the position of a star in F062–F129 can be offset from its red-band
position by an amount that depends on its colour (up to about 1.5 mas in the test pixels). The image zero points there rest on few images, and in some pixels two images of
the same filter differ by up to about 0.05 mag.

## Missing edge pixels

Three order-10 HEALPix pixels at the mosaic edge are not in the catalog: 7389805, 7379149 and
7379637. Each overlaps the mosaic only in a sliver, with 35, 109 and 119 detections in total, too
few to align the images, so their stars are missing from this release.
