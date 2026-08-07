# Logo assets

The mark is a modulated radial graph: nodes at varying radius and size
around a hub, both following a three-fold sine. Read it as a polar
constellation — radius is amplitude, angle is phase — or as a node and
its neighbourhood.

| File | Use |
|---|---|
| `logo.svg` | Primary. Indigo `#171790`. Anything 40px and up — slides, posters, letterhead. |
| `logo-white.svg` | Same mark reversed, for dark backgrounds. |
| `logo-1024.png` `logo-512.png` | Raster, transparent background, for tools that will not take SVG (Word, older PowerPoint). |
| `logo-small.svg` | Optical size for 16–24px. Same nine nodes, heavier stroke. Used in the masthead. |
| `favicon.svg` | White on an indigo tile. Browser tabs. |
| `favicon-32.png` `favicon-16.png` | Raster fallbacks. |
| `apple-touch-icon.png` | 180px, iOS home screen. iOS applies its own rounding. |

Two optical sizes exist because the primary's hairline spokes disappear
below about 24px. Both keep all nine nodes — the identity does not change
between sizes, only the stroke weight.

If the mark is ever regenerated: the reduction must change the harmonic,
not only the node count. Six nodes against a three-fold sine samples the
modulation to exactly zero at every spoke and collapses into a snowflake.
