# The Theory of Insurance

An English-language textbook on risk sharing, contracts, and credible protection. The book uses a common model to examine collective pooling, information, incentives, asset–liability management, guarantees, default, and the role of insurance in the economy.

By Jan-Hendrik Weinert.

[Book website](https://janwein.github.io/the-theory-of-insurance/) · [Read the revised PDF](https://janwein.github.io/the-theory-of-insurance/book/the-theory-of-insurance.pdf) · [Front cover PDF](https://janwein.github.io/the-theory-of-insurance/book/the-theory-of-insurance-front-cover.pdf)

The revised December 2026 edition has 26 chapters in six parts, 20 explanatory figures, 183 worked solutions, 58 references, mathematical tools, and a chapter-by-chapter model atlas.

## Reading and source files

- [Manuscript](Manuscript/book.tex), [chapters](Chapters/), and [appendices](Appendices/)
- [Chapter guide](Outlines/chapter-titles-guide.md) and [common-model atlas](Appendices/common-model-atlas.tex)
- [Topic coverage review](Research/topic-coverage-review.md), [figure design](Research/figure-design.md), and [source ledger](Research/source-ledger.json)
- [Website template](Website/index.html) and [published files](docs/)

## Build and verification

Use Python 3.10 or later and pdfLaTeX with the packages listed in `Manuscript/book.tex` and `Manuscript/design.tex` installed. The figure PDFs and manual bibliography are included.

1. Run `python tools/build_book.py` to compile the PDF into `output/pdf/`.
2. With Poppler's `pdfinfo`, `pdfseparate`, and `pdftoppm` on PATH, run `python tools/build_site.py` to update the copy in `docs/book/`, export the front cover, and regenerate all chapter links from the new PDF destinations.
3. Run `python -m http.server --directory docs` to preview the site. GitHub Pages serves the `docs` directory on `main`.

To regenerate vector assets, run `python Figures/make_figures.py` with ReportLab installed. The site fonts include their SIL Open Font License notices in `docs/assets/fonts/`.

`python tools/audit_manuscript.py` and `python tools/audit_completion_structure.py` check inclusion, numbering, citations, and exercise/solution identities. The eight `Research/verify_*.py` scripts use the Python standard library and exercise the constructed examples. See the [verification record](Research/revision-verification.json) for scope and counts.
