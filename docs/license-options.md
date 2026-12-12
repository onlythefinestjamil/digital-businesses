# License options for the art and the code

Draft only. This file does not add a `LICENSE`, does not change the public repo, and does not pick a row.

The repository is public and has no `LICENSE` file. In that state the copyright stays with the owner. People can look at the files on GitHub. They do not receive a right to copy the pages, sell them, or reuse the generators. GitHub's own terms let GitHub host the repo. They are not a public reuse license.

The art and the code are different assets. A single root `LICENSE` is easy to misread as covering both. If the two should differ, say so in the file itself and name the paths it covers.

## Code (generators, tests, workflow)

| Option | What other people could do | Watch-out |
| --- | --- | --- |
| No license file (today) | View the code. No reuse grant. | The repo is still public, so the code is visible. |
| MIT | Use, change, and ship the code, including in closed products, with attribution. | A root MIT file is often read as covering the SVGs too. |
| Apache-2.0 | Same idea as MIT, plus a patent grant. | Same footgun if it sits at the repo root without an art exception. |
| GPL-3.0 | Use and change the code, but distributed changes stay under GPL. | A poor fit if a printer or a closed app should link the generators without taking the book GPL. |
| Proprietary / all rights reserved, written down | Same practical result as today, but stated on purpose. | Still not a private repo. Visibility and permission are different. |

## Art (SVG pages, PDF, character drawings)

| Option | What other people could do | Watch-out |
| --- | --- | --- |
| All rights reserved (today) | Look. Not copy the pages into another book or product. | A buyer of a future book needs a separate personal-use grant. That grant is a product license, not a repo license. |
| CC BY | Copy and sell the art if they credit the owner. | Gives away the commercial exclusive. |
| CC BY-NC | Copy for non-commercial use with credit. | "Non-commercial" is disputed, and it still allows sharing the pages. |
| CC BY-NC-ND | Non-commercial sharing of the unchanged files, with credit. | "No derivatives" fights with the point of a coloring page. It also does not stop someone from tracing a shared file. |
| CC0 / public domain | Anyone can use the art for anything. | Not a sales exclusive. |

## Decisions still open

1. Code row.
2. Art row.
3. If the rows differ, whether the split is a root notice plus a folder notice, instead of one `LICENSE`.
4. Whether the GitHub repo stays public once a row is chosen. A public repo plus an open license publishes the art. A public repo plus all-rights-reserved keeps it visible without a reuse grant. A private repo is a third choice and is not made here.
5. The personal-use grant a future buyer would get. That is not written here, and no price is set.

Do not add the `LICENSE` file until those rows are picked.
