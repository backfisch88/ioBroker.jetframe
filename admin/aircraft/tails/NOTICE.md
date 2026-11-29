# Notice

## Fin drawings in `abby-*.svg`

The files in `abby-*.svg` are the fin drawings of https://github.com/abbyfour/airline-tails (Apache License 2.0, copy of the
licence in `LICENSEabbyfour`, also https://www.apache.org/licenses/LICENSE-2.0).

Changes from the originals: the root `<svg>` element got a fixed size of 514 x 462 and `preserveAspectRatio="none"`
so every drawing fits the fin frame of JetFrame; the `-b.svg` files are the same drawings mirrored for the port side
(for a few wordmarks the lettering is mirrored back so it stays readable). The drawing content itself is unchanged.
They are used for every airline abbyfour covers.

## Simplified own fins

The other fins in this folder are simplified: some were reduced to a few flat colour areas based on the abbyfour
drawings (aria-label "JetFrame fin (simplified)"; coarse polygon drawing, colours reduced, small details left out),
the rest were drawn freehand as strongly abstracted colour blocks and are not copies of any third-party artwork.
They are used for airlines abbyfour does not cover.

## Special liveries, gear and other images

The `jf-special-*.png` fins (special liveries), the landing gear images (`gear-*`), the helicopter and propeller images and the
other `.png` files in this folder were created for JetFrame with AI. They are artistic approximations, not official depictions.

## Marks

The fins are stylised depictions of aircraft liveries. Airline names, marks and liveries belong to their owners.
Logo files from other sources (Soaring Symbols, logo.dev) are not part of this package; they are only loaded at runtime
from the sources set up in the adapter.
