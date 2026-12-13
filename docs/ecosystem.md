# Where PharmaSearch fits

A developer may have the right to use a local catalogue but no right to redistribute it. A small offline application may also need to explain why an almost identical label was rejected. PharmaSearch focuses on that intersection, including French abbreviations, English requests and a limited Spanish vocabulary. It delegates vocabulary and source quality to local reviewers.

| Existing work | Useful starting point | What PharmaSearch adds to that workflow |
| --- | --- | --- |
| [RapidFuzz](https://github.com/rapidfuzz/RapidFuzz) | Fast general string metrics and extraction | A constrained label grammar, explicit ingredient-to-strength checks and reasons for abstention. Use a dedicated similarity library for broader high-throughput string work. |
| [medkit entity matching](https://medkit-lib.org/tutorial/entity_matching.html) | Clinical text processing and dictionary matching, including a French medication example | A narrow, standalone second check for an already isolated label. No clinical document pipeline or model. |
| [PythonThesorimed](https://github.com/jgirardet/pythonthesorimed) | Python interface and fuzzy drug lookup for a specific database | A source-independent JSON contract and order-independent matching for separately named ingredients. No embedded mapping to that database. |
| [infomedicament_data](https://github.com/betagouv/infomedicament_data) | Processing French medicine information, including product characteristics and components | An offline lookup layer for manually curated rows from permitted sources. The CIS reader alone cannot replace full source processing. |
| [Open Medication Catalogue](https://github.com/open-medication/open-medication-catalog) | National dataset transformation and SQLite/FHIR release tooling | Local matching over a smaller validated subset. Future adapters could attach source identities after reviewing the terms of each dataset. |
| [Open Concept Lab](https://github.com/OpenConceptLab) and [OpenMRS integration](https://github.com/openmrs/openmrs-module-openconceptlab) | Shared terminology management, distribution and import | An application can keep a separate local index for reviewed aliases and use unambiguous source IDs for reconciliation. No native OCL or FHIR support is claimed. |

These projects address overlapping needs. The comparison describes documented scopes, not a comparative trial. This project makes no priority claim. In particular, support for French medication text predates this work.

## Independent uses

- A pharmacy software team can show the exact conflict between a selected form and a similar label, without any inventory connection.
- A research engineer can count ambiguous and incompatible entries before a terminology migration using [the aggregate example](../examples/review.py).
- A class can extend the [synthetic cases](../benchmarks/cases.py) with a spelling ambiguity in a new language, then check whether the matcher abstains.
- A terminology curator can stage local [CIS labels](catalogues.md), review the source version and build a controlled subset for offline lookup.

The maintainer welcomes synthetic counterexamples and small, independently reviewed language additions. See [the roadmap](../ROADMAP.md).
