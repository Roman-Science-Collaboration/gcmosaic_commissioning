# Skycells

Roman Level 3 (L3) mosaics are cut into fixed sky tiles called skycells. Each skycell has a core
of 4800 × 4800 pixels at 0.055″ (264″ on a side) and a border of 100 pixels that overlaps its
neighbours. Each catalog row carries the skycell whose core holds the star's position, so a star
can be found in the matching L3 coadd.

## Two sets of names

The skycells are defined by a CRDS reference file, and the file's latest version renamed them:

| Skymap | Name of one cell | Used by |
|---|---|---|
| `roman_wfi_skycells_0002.asdf` (current) | `267m27x51y30` | Current CRDS, romancal and CrowdPhot.jl |
| `roman_wfi_skycells_0001.asdf` (earlier) | `267m27x30y49` | The program 1054 L3 products now on MAST (romancal 1.0.2) |

The cells are the same and only the names differ. The first part (`267m27`) names the projection
region in both. The cell indices swap and one is mirrored:

> `x`AA`y`BB in `_0001` is `x`(100 − BB)`y`AA in `_0002`.

We checked this on two MAST coadds. The centres of `267m27x29y48` and `267m27x30y49` match the
`_0002` cells `267m27x52y29` and `267m27x51y30` to 10⁻⁵ deg.

## Catalog columns

| Column | Naming | Use it to |
|---|---|---|
| `skycell` | `_0002` (current) | Match current CRDS and romancal products |
| `skycell_v1` | `_0001` (earlier) | Match the L3 file names now on MAST |

When MAST reprocesses the L3 products with a current romancal, their names should change to the
`skycell` column's.

## Which cell owns a star

Neighbouring cells' cores overlap where projection regions meet. There a star's position falls
in more than one core, and we assign it to the one CrowdPhot.jl's `skycell_at` picks.
