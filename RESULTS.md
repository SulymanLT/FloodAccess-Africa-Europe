# Ahr 2021: what a hospital evacuation changes in a mapped-network scenario

Scope: technical case study, not validated flood closure or patient access. The evacuation of Maria-Hilf is documented by [Ahrweiler district on 17 July](https://kreis-ahrweiler.de/update-und-pressekonferenz-zur-dramatischen-lage-im-kreis-ahrweiler/). The study does not infer that all other facilities accepted patients, or that every affected-area intersection represented a blocked road.

The predeclared four comparisons use the same 49 eligible settlement centres (one of 50 mapped candidate towns/villages was not baseline-reachable). Counts are points, not inhabitants. Across all four halo and segment-overlap sensitivities, outcomes below were identical to shown precision. 36 mixed DLR areas union to 11.529 km² in ETRS89/UTM 32N.

| Hypothetical scenario | Reached | No modeled path | Median additional km among reached vs baseline | Max additional km |
|---|---:|---:|---:|---:|
| Neither restriction | 49 | 0 | 0.00 | 0.00 |
| Only exclude Maria-Hilf | 49 | 0 | 0.00 | 2.83 |
| Only remove affected-area overlap edges | 25 | 24 | 0.13 | 14.20 |
| Apply both restrictions | 25 | 24 | 3.41 | 16.37 |

Excluding Maria-Hilf alone lengthened paths for 12 of 49 eligible centres in the broad facility roster. Conditional on the road-screen scenario and on remaining connected, excluding the evacuated hospital lengthened paths for 14 of 25 centres compared with the same roads and static facility roster. The loss of a destination matters even when the modeled disconnect count does not change.

The road screen removes 5,169 native OSM node-to-node graph edges at a 2 m overlap cut, and 3,510 at 10 m. These are neither road incidents nor independent observations. The DLR map includes debris, sediment and damage rather than event-time water only. Its date and the county notice are close, but not synchronized traffic or admission logs. OSM archive predates the event by about six months; fringe routes across the Rhineland-Palatinate state boundary are absent. A directed, time-resolved emergency routing benchmark would require passability records, alternative-facility service status and contemporaneous transport topology.
