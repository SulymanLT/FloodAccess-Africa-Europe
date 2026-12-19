# Hospital access in the Ahr Valley flood of July 2021

**Removing the evacuated hospital changed route lengths for 14 of 25 settlements that retained access. The number disconnected stayed at 24 of 49.**

![Ahr Valley | Median extra distance among reachable settlements (km)](comparison.svg)

[Summary table](summary.csv) · [Check the calculations](check.py) · [Research portfolio](https://github.com/SulymanLT/flood-infrastructure-research)

The analysis uses a pre-flood OpenStreetMap network and 36 mapped damage polygons. The four combinations of two boundary buffers and two overlap thresholds gave the same disconnection count. The median increase among accessible origins was 0.13 km with the road screen alone and 3.41 km with both restrictions. These medians use the original baseline. [Full scenario comparison](RESULTS.md) · [Study design](PROTOCOL.md)

The repository covers the German case of the Africa–Europe project. A separate Nigerian study uses population-weighted origins and satellite water masks. Directly pooling the two estimates would mix different populations and hazard definitions.

## Check the result

Run `python check.py` with Python 3.10 or later to check the summary checksum and table structure and redraw the figure without network access. After the full workflow below, run the following from the repository root to compare your new results with those aggregates.

```sh
python check.py output/receipt.json
```

## Methods and reproduction

The main question is whether assuming a static list of hospitals gives the same modeled access result as excluding a hospital with independently documented evacuation. The [Ahrweiler district notice issued 17 July 2021](https://kreis-ahrweiler.de/update-und-pressekonferenz-zur-dramatischen-lage-im-kreis-ahrweiler/) independently documents Maria-Hilf's complete evacuation; other destinations are assumed available, not verified. The [DLR/ZKI activation](https://activations.zki.dlr.de/en/activations/items/ACT152/) maps mixed affected areas from 16 July imagery; it is not a water-only or closure map. [Archived Jan 2021 road network](https://download.geofabrik.de/europe/germany/rheinland-pfalz.html): © OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright).

Run with Python 3.12:
```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
bash replay.sh
```
Downloads approximately 178 MB anonymously, checks exact bytes against checksums, then writes `output/receipt.json`. Inputs and derived data are not tracked. Results represent unweighted named settlement points, not population. The graph includes no cross-state routes outside the source extract, direction/turn rules, time estimates or emergency protocols. Baseline nodes are held fixed after masking. Shortest simulated route length is not a statement about actual patient movement or road operations. Distance amplification for still-reached origins and disconnection are assessed separately.

## Scenario interpretation
The graph is clipped to the mapped area bounding rectangle plus an 8 km or 12 km rectangular halo. We calculate four combinations of a road overlap threshold (2 or 10 m) and clip extent; these settings share the same sources. No counts are independent statistical replicates. Snap-to-road distance is not included in routed lengths. Administrative boundaries may eliminate alternative paths; no actual route status is inferred.

Maria-Hilf's historical OSM site is way 109787970 by name. The [hospital's own directions](https://www.marienhaus-klinikum-ahr.de/anfahrt) confirm the facility at Dahlienweg 3. We additionally run a **post hoc roster sensitivity**, excluding the [Ehrenwall specialist psychiatric/neurological clinic](https://www.ehrenwall.de/images/ehrenwall/pdf/Q-Bericht_2024.pdf#page=4) and [Brohltal geriatric rehabilitation clinic](https://www.marienhaus-klinikum-ahr.de/wir-ueber-uns/portrait). The clinical report also documents that Ehrenwall itself was severely flood-affected. This is not an exhaustive acute-care roster and does not establish the other sites' service availability.

## Attribution

Sulyman Lukman Oluwatoyin · Department of Railway Engineering, University of Abuja · [ORCID](https://orcid.org/0009-0009-7205-2823)

Research pilot, December 2026. Cite the repository URL and commit used. Original code is shared for inspection with no additional reuse license granted. Source providers retain their rights. The summary contains aggregate research results only.
