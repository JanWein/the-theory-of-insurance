# Visual language of the revised edition

Every explanatory figure earns its place by showing a relationship that is harder to see in equations or prose alone. The 12 new diagrams connect directly to chapter examples. The earlier eight figures use the same plotting conventions.

| Figure | What the reader can see |
| --- | --- |
| 2.1 Collective sharing | The realized transfer equalizes two fortunes without restoring the resources consumed by the loss. |
| 5.1 Promise and performance | The same assets can be equity, cash paid to claimants, or insufficient backing as the claim count changes. |
| 8.1 Prevention and coverage | More cover lowers the value of high effort. The intersection with its cost determines the implementable boundary. |
| 10.1 Screening menu | Indifference curves make the two incentive constraints visible alongside type-specific fair prices. |
| 13.1 Claims development triangle | Observed payments, projected development, and the unpaid amount occupy distinct cells. |
| 14.1 Joint asset–liability states | Identical asset and claim marginals support different payments when paired differently. |
| 15.1 Guarantee floor | The difference between the account and the floor is a separate contingent payment. |
| 16.1 Ruin paths | The same terminal resources can follow either a feasible path or an earlier failed payment. |
| 19.1 Renewal funding | The excess initial premium backs the expected later renewal gap. |
| 21.1 Public benefit | The welfare maximum is visible after the tax and effort adjust to the benefit. |
| 23.1 Participation | Each payoff slope allocates a different share of investment gains. |
| 24.1 Credit recovery | Debtor recovery, actual insurance payment, and retained loss add to the invoice. |

## Conventions

- Deep ink carries text and neutral series. Petrol marks available funds, delivered payments, or the main outcome. Copper marks retained loss, a shortfall, or another adverse amount.
- Hatching identifies shortfalls when they occupy an area. Dashed outlines distinguish a promised claim from a funded asset. Plots use line style and labels to distinguish series. Meaning is readable without relying on color.
- Axes name their quantity and unit or scale. Direct labels indicate a threshold or state where it matters. Captions state the economic question and assumptions. Plots omit decorative grid lines that do not help compare magnitudes.
- The PDF retains vector text and plots. A serif reading face and a sans-serif hierarchy are used across chapter openings, figure labels, and page furniture. The dark cover illustration shares the exposure, collective, and layer geometry used on the website.
- The site uses self-hosted Inter and STIX Two Text for browser text. Both distributions include their corresponding SIL Open Font License notices. The book uses Latin Modern with the TeX distribution's font package.

Run `python Figures/make_figures.py` with ReportLab to reproduce the plots and the shared cover motif from the model examples. The website uses SVG exports from the same drawings. Charts are illustrations of the chapter parameters.
