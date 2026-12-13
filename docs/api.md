# Python and command line API

The 0.1 API is provisional. Import public objects from `pharmasearch`. The optional file reader lives in `pharmasearch.bdpm`.

## Load and query

```python
from dataclasses import asdict
from pharmasearch import Catalog, parse_query, parse_strength

index = Catalog.load("examples/catalog.json")
assert parse_strength("50mg/5ml") == parse_strength("10 g/l")
assert parse_query("Zefalyne 25 mg cp").form == "tablet"
result = index.search("sovalune 5mg + noravelle 25mg capsule")
assert result.selected_id == "duo"
assert index.get(result.selected_id).ingredients[0].label == "25 mg"
payload = asdict(result)
```

| Call | Contract |
| --- | --- |
| `Catalog(data)` | Validate a dictionary and build independent in-memory indexes. Copy values into frozen records. |
| `Catalog.load(path)` | Open a trusted local JSON path. Raises `OSError` on file errors or `CorpusError` on invalid data. |
| `index.corpus` | `Corpus(version, source, products)` with an immutable tuple of products. |
| `index.get(identifier)` | Fetch a `Product` by exact stored ID. Unknown IDs raise `KeyError`. |
| `index.search(text, *, fuzzy=True, limit=10)` | Return `Result`. Invalid text becomes `invalid`. Options require a bool and an integer from 1 through 100. Bad options raise `ValueError`. |
| `normalize(text)` | Fold case, selected Latin diacritics, apostrophes and whitespace. Keeps digits, separators, plus and slash. |
| `form_code(text)` | Normalize a supported form or a canonical code. |
| `parse_strength(text)` | Return `Strength(value, unit, basis)` with exact `fractions.Fraction` arithmetic. |
| `parse_query(text)` | Return `Query(terms, form, identifier, sentence)`. Each `Term` binds a name to an optional strength. |
| `read_cis(path, *, updated, encoding="cp1252")` | Iterate original French specialty rows for review. See [the data guide](catalogues.md). |

The four parsing functions raise `ValueError` on unsupported input. `CorpusError` also derives from `ValueError`. A product exposes `id`, `name`, `aliases`, `form` and `ingredients`. An ingredient carries `name`, `aliases`, parsed `strength` and original strength `label`. Use `asdict(result)` for JSON. A parsed strength in a product uses a Fraction and needs explicit serialization.

## Result contract

`status` is one of `match`, `review`, `ambiguous`, `unknown`, `invalid` or `incompatible`. `reason` gives the decision code and `version` identifies the local snapshot. Only `match` sets `selected_id`. No state grants authority to act on a medicine.

- `candidates` contains `Candidate(id, score, evidence, review)`. Use `get` to render the complete source label. Review flags include missing form or strength, spelling edits, a sentence or an unnamed combination.
- `excluded` contains `Exclusion(id, conflicts)`. Conflicts include strength, form, composition and an unbound combination strength.
- `total` and `excluded_total` count all compatible and rejected rows before truncation. Each list is limited separately. Multiple compatible rows remain ambiguous even when one has a higher score.
- `#a25` uses a catalogue identifier in its own namespace. Never interpret an arbitrary package or regulatory code without a source-specific mapping. The result establishes row identity only.

## Accepted labels

A label has one or more names joined by `+`, each followed by its own optional strength, then a shared form. Use `noravelle 25 mg + sovalune 5 mg capsule`. A brand with multiple active ingredients cannot bind a single number. A single ingredient cannot select a combination.

The parser accepts selected request frames such as `Je cherche …`, `Qui peut me dépanner avec … ?`, `Where can I find …?` and `Busco …`. Such results require review. It is a bounded whole-query parser. It does not search arbitrary paragraphs or understand all negatives, multilingual scripts, salts, routes, packaging or release modifiers. Do not strip qualifiers upstream to force a result.

## CLI

```sh
python -m pharmasearch examples/catalog.json --check
python -m pharmasearch examples/catalog.json --exact --limit 3
```

The second command reads UTF-8 stdin until EOF, one query per line. Output is one JSON object per input line. `--check` validates the file and prints its row count. The installed `pharmasearch` entry point has identical arguments. Exit 0 means processing completed, including abstentions. Exit 2 indicates a usage, catalogue, oversized input line or encoding error. Earlier responses may already have been emitted. Do not pass a query as a command-line argument.
