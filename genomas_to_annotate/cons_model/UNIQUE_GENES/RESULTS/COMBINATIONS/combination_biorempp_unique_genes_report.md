# BioRemPP-only unique KO/gene analysis by combination

## Scope

- Database used: `BioRemPP_Results (9).csv` merged with `src/data/databases/biorempp_db.csv`.
- No KEGG, HADEG, DCPIP, or external database was used in the calculations.
- Feature definition: unique pair `ko + genesymbol`.
- Combinations analyzed separately to avoid mixing consortium-specific intersections.

## Combinations

| Combination | Isolates | Targets |
|---|---|---|
| `aliphatic_consortium` | `BD127 + E7 + BD117` | `Aliphatic` |
| `polyaromatic_consortium` | `BD120 + BD54 + BD117` | `Polyaromatic` |
| `negative_control` | `BD161 + BD2 + BD147` | `Aliphatic, Polyaromatic` |

## Summary

### aliphatic_consortium - Aliphatic

Isolates: `BD127 + E7 + BD117`

| Sample | Total KO/gene features | Unique KO/gene features | Compounds | Compounds linked to unique features |
|---|---:|---:|---:|---:|
| `E7` | 60 | 21 | 34 | 19 |
| `BD127` | 56 | 16 | 43 | 27 |
| `BD117` | 39 | 10 | 27 | 9 |

### negative_control - Aliphatic

Isolates: `BD161 + BD2 + BD147`

| Sample | Total KO/gene features | Unique KO/gene features | Compounds | Compounds linked to unique features |
|---|---:|---:|---:|---:|
| `BD161` | 50 | 22 | 38 | 29 |
| `BD2` | 35 | 8 | 21 | 8 |
| `BD147` | 16 | 7 | 17 | 12 |

### negative_control - Polyaromatic

Isolates: `BD161 + BD2 + BD147`

| Sample | Total KO/gene features | Unique KO/gene features | Compounds | Compounds linked to unique features |
|---|---:|---:|---:|---:|
| `BD161` | 34 | 10 | 28 | 15 |
| `BD2` | 22 | 2 | 18 | 1 |
| `BD147` | 9 | 1 | 4 | 1 |

### polyaromatic_consortium - Polyaromatic

Isolates: `BD120 + BD54 + BD117`

| Sample | Total KO/gene features | Unique KO/gene features | Compounds | Compounds linked to unique features |
|---|---:|---:|---:|---:|
| `BD120` | 40 | 14 | 27 | 19 |
| `BD54` | 29 | 9 | 28 | 14 |
| `BD117` | 19 | 3 | 17 | 4 |

## Interpretation note

Unique KO/gene features are unique only within each analyzed combination and target. A feature with zero uniqueness in one combination can still be useful biologically, but it is shared with at least one other isolate in that same segment.
