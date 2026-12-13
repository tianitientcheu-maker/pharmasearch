# Bring a local catalogue

Use one UTF-8 JSON object per source snapshot. The small [demo](../examples/catalog.json) is fictional. Keep real input outside this repository. Use controlled paths and file permissions, and load only data you have permission to process.

```json
{
  "schema": 1,
  "version": "invented-1",
  "source": "Synthetic workshop",
  "products": [
    {
      "id": "a25",
      "name": "Zéfalyne",
      "aliases": ["Zefalina"],
      "form": "comprimé",
      "ingredients": [
        {"name": "noravelle", "aliases": ["noravella"], "strength": "25 mg"}
      ]
    }
  ]
}
```

| Field | Validation |
| --- | --- |
| Root | Exactly `schema` (integer 1), `version`, `source` and `products`. Source and version are nonblank printable strings up to 128 characters without outer spaces. Never put personal data in them. |
| Products | 1–50,000 rows in a file up to 16 MiB. Duplicate JSON keys, duplicate IDs and unexpected fields fail the whole load. A UTF-8 BOM is allowed. |
| Product | `id`, `name`, `form`, `ingredients` and optional `aliases`. Use one distinct ID per row. IDs match `[a-z0-9][a-z0-9._:-]{0,47}`. |
| Ingredient | `name`, `strength` and optional `aliases`. Use one to four named ingredients. Names and aliases cannot overlap across ingredients in one product. |
| Names | Latin words with supported accents, internal spaces, hyphens or apostrophes. Three letters minimum, up to 64 normalized characters. Avoid numbers, form suffixes and reserved sentence words. Use the brand alone in `name`. |
| Aliases | At most 16 unique normalized names per list. They are row-specific. Curate synonyms for each market. Do not infer that salts, different substances or translations are interchangeable. |

Strengths support g, mg, mcg, µg, ug, UI and IU. Volume denominators use mL or L with an optional amount. Percentages need m/m, w/w, m/v, w/v or v/v. Mass, activity and percentage remain separate. Positive decimals use a period or comma, up to eight whole digits and six fractional digits. Three digits after a separator with a nonzero whole part are ambiguous. Do not add thousands separators. Avoid unlabelled units, fractions such as `1/2`, ranges, package sizes and usage instructions.

Supported form codes are `tablet`, `extended_tablet`, `effervescent_tablet`, `capsule`, `syrup`, `suppository`, `oral_solution`, `oral_suspension`, `cream`, `ointment`, `gel`, `eye_drops` and `patch`. See [the closed vocabulary](../src/pharmasearch/normalization.py) for search spellings. Keep unsupported presentations out of this index if the schema cannot preserve important qualifiers.

## Stage French public records

The [French BDPM download page](https://base-donnees-publique.medicaments.gouv.fr/telechargement) links the original licence, format and specialty file. Review the current conditions before obtaining any data. Preserve the source values and meaning, state the official source and update date, account for corrections between periodic releases and avoid implying official endorsement. Keep source data separate from this software licence.

```python
from datetime import date
from pharmasearch.bdpm import read_cis


def stage(local_path, official_update_date):
    # Pass the actual update date displayed by the source in YYYY-MM-DD.
    return list(read_cis(local_path, updated=date.fromisoformat(official_update_date)))
```

The reader expects headerless `CIS_bdpm.txt` with twelve tab-separated columns and an eight-digit CIS. It preserves the original name and form plus source URL and update date, rejects duplicate IDs, empty files and malformed rows, and supports `cp1252` or `utf-8-sig`. Choose the correct encoding for the edition. Validate the complete stream before using any entries. It does not read the composition or package tables. A CIS identifies a specialty, not a particular package. Never infer formulation, strength, approval or availability from this reader. Create your own schema 1 rows only after independent review of the relevant evidence. No public records are shipped.
