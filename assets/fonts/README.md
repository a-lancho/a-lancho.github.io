# Fonts

Three open-licence families, self-hosted so no request ever leaves
a-lancho.github.io:

| Role    | Family        | Licence         |
|---------|---------------|-----------------|
| Display | Newsreader    | SIL OFL 1.1     |
| Body    | Public Sans   | SIL OFL 1.1     |
| Mono    | IBM Plex Mono | SIL OFL 1.1     |

Run `./fetch-fonts.sh` from the repo root to download them here, along
with `OFL.txt`. Until then the site falls back to Palatino, the system
sans and Menlo, which renders correctly — just not in the intended faces.

## Why OFL.txt is here

All three fonts are free to use and to redistribute. The licence asks
one thing in return: if you hand out the font *files* — which a website
does, every time a browser downloads them — the licence text travels
with them. `OFL.txt` is that copy. Nothing else is required: no
attribution on the page, no notice in the footer.

If `fetch-fonts.sh` could not download it, save the text from
https://openfontlicense.org/documents/OFL.txt as `assets/fonts/OFL.txt`.
