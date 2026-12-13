"""Names propose a shortlist. Explicit discrepancies remove rows before ranking."""

from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from .corpus import Product, read, validate
from .normalization import Query, normalize, parse_query


@dataclass(frozen=True, slots=True)
class Candidate:
    id: str
    score: int
    evidence: tuple[str, ...]
    review: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Exclusion:
    id: str
    conflicts: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Result:
    status: str
    reason: str
    version: str
    selected_id: str | None = None
    candidates: tuple[Candidate, ...] = ()
    excluded: tuple[Exclusion, ...] = ()
    total: int = 0
    excluded_total: int = 0


def _keys(item):
    for name in (item.name, *item.aliases):
        yield normalize(name).replace("-", " ").replace("'", " ")


def _distance(left: str, right: str, limit: int) -> int | None:
    """Banded optimal string alignment distance, with adjacent transpositions."""
    if abs(len(left) - len(right)) > limit:
        return None
    outside = limit + 1
    previous = list(range(len(right) + 1))
    older = previous
    for i, char in enumerate(left, 1):
        current = [i] + [outside] * len(right)
        start, end = max(1, i - limit), min(len(right), i + limit)
        for j in range(start, end + 1):
            cost = int(char != right[j - 1])
            current[j] = min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + cost)
            if i > 1 and j > 1 and char == right[j - 2] and left[i - 2] == right[j - 1]:
                current[j] = min(current[j], older[j - 2] + 1)
        if min(current) > limit:
            return None
        older, previous = previous, current
    return previous[-1] if previous[-1] <= limit else None


def _compare(
    query: Query, product: Product, binding: tuple[int, ...], identity: str, edits: int
):
    reasons, conflicts, evidence = [], [], [identity]
    score = {"brand": 60, "ingredient": 60, "synonym": 55, "spelling": 40}[identity] - edits * 5
    if edits:
        reasons.append(f"edits_{edits}")
    if query.sentence:
        reasons.append("sentence")
    if query.form is None:
        reasons.append("missing_form")
    elif query.form != product.form:
        conflicts.append("form")
    else:
        evidence.append("form")
        score += 10
    if not binding:
        # A brand cannot tell us which ingredient owns a given number.
        if any(term.strength for term in query.terms):
            conflicts.append("unbound_strength")
        else:
            reasons.append("unnamed_combination")
    elif len(set(binding)) != len(product.ingredients) or len(binding) != len(
        product.ingredients
    ):
        conflicts.append("composition")
    else:
        for term, idx in zip(query.terms, binding, strict=True):
            if term.strength is None:
                reasons.append("missing_strength")
            elif term.strength != product.ingredients[idx].strength:
                conflicts.append("strength")
        if "strength" not in conflicts and "missing_strength" not in reasons:
            evidence.append("strength")
            score += 20
    if conflicts:
        return Exclusion(product.id, tuple(sorted(set(conflicts))))
    return Candidate(product.id, score, tuple(evidence), tuple(dict.fromkeys(reasons)))


class Catalog:
    """A self-contained, indexed snapshot. Use one catalogue per source/market."""

    def __init__(self, data: dict):
        self.corpus = validate(data)
        self._products = {row.id: row for row in self.corpus.products}
        self._brands = defaultdict(dict)
        self._ingredients = defaultdict(dict)
        self._by_length = defaultdict(list)
        spellings = set()
        for product in self.corpus.products:
            for alias, key in enumerate(_keys(product)):
                self._brands[key][product.id] = bool(alias)
                if not alias and len(product.ingredients) == 1:
                    spellings.add(key)
            for idx, component in enumerate(product.ingredients):
                for alias, key in enumerate(_keys(component)):
                    self._ingredients[key][product.id] = (idx, bool(alias))
                    if not alias and len(product.ingredients) == 1:
                        spellings.add(key)
        for key in sorted(spellings):
            if " " not in key and len(key) >= 6:
                self._by_length[len(key)].append(key)

    @classmethod
    def load(cls, path: str | Path) -> "Catalog":
        return cls(read(path))

    def get(self, identifier: str) -> Product:
        """Return the validated label with the original strength strings."""
        return self._products[identifier]

    def _nearby(self, key):
        if " " in key or len(key) < 6:
            return
        for size in range(len(key) - 2, len(key) + 3):
            limit = 2 if min(len(key), size) >= 8 else 1
            if abs(size - len(key)) > limit:
                continue
            # Each edit touches at most two adjacent chunks. At least one
            # disjoint chunk survives a candidate within the distance limit.
            count = 2 * limit + 1
            chunks = [
                key[i * len(key) // count : (i + 1) * len(key) // count] for i in range(count)
            ]
            for other in self._by_length.get(size, ()):
                if any(chunk in other for chunk in chunks):
                    edits = _distance(key, other, limit)
                    if edits:
                        yield other, edits

    def _bindings(self, query: Query, fuzzy: bool):
        names = [term.name for term in query.terms]
        if len(names) > 1:
            tables = [self._ingredients.get(name, {}) for name in names]
            ids = set().union(*tables)
            for identifier in sorted(ids):
                pairs = [table.get(identifier, (-1, False)) for table in tables]
                indices = tuple(pair[0] for pair in pairs)
                if -1 in indices:
                    yield Exclusion(identifier, ("composition",))
                    continue
                identity = "synonym" if any(pair[1] for pair in pairs) else "ingredient"
                yield _compare(query, self.get(identifier), indices, identity, 0)
            return

        key = names[0]
        if key in self._brands or key in self._ingredients:
            keys = [(key, 0)]
        elif fuzzy:
            keys = self._nearby(key)
        else:
            return
        for word, edits in keys:
            brands = self._brands.get(word, {})
            ingredients = self._ingredients.get(word, {})
            for identifier in brands.keys() | ingredients.keys():
                row = self.get(identifier)
                if edits and len(row.ingredients) != 1:
                    continue
                if identifier in brands:
                    kind = "synonym" if brands[identifier] else "brand"
                    indices = (0,) if len(row.ingredients) == 1 else ()
                else:
                    idx, alias = ingredients[identifier]
                    kind = "synonym" if alias else "ingredient"
                    indices = (idx,)
                yield _compare(query, row, indices, "spelling" if edits else kind, edits)

    def search(self, text: str, *, fuzzy: bool = True, limit: int = 10) -> Result:
        """Return a textual classification. Truncation never resolves ambiguity."""
        if type(limit) is not int or not 1 <= limit <= 100 or type(fuzzy) is not bool:
            raise ValueError("invalid_options")
        version = self.corpus.version
        try:
            query = parse_query(text)
        except ValueError as exc:
            return Result("invalid", str(exc), version)
        if query.identifier is not None:
            key = query.identifier
            if key in self._products:
                item = Candidate(key, 100, ("identifier",), ())
                return Result("match", "identifier", version, key, (item,), total=1)
            return Result("unknown", "identifier_absent", version)
        accepted, rejected = {}, {}
        for result in self._bindings(query, fuzzy):
            if isinstance(result, Exclusion):
                rejected[result.id] = result
            elif result.id not in accepted or result.score > accepted[result.id].score:
                accepted[result.id] = result
        ranked = sorted(accepted.values(), key=lambda row: (-row.score, row.id))
        excluded = sorted(rejected.values(), key=lambda row: row.id)
        selected = None
        if not ranked:
            status, reason = (
                ("incompatible", "conflict") if excluded else ("unknown", "name_absent")
            )
        elif len(ranked) > 1:
            status, reason = "ambiguous", "multiple_candidates"
        elif ranked[0].review:
            status, reason = "review", ranked[0].review[0]
        else:
            status, reason = "match", "complete_label"
            selected = ranked[0].id
        return Result(
            status,
            reason,
            version,
            selected,
            tuple(ranked[:limit]),
            tuple(excluded[:limit]),
            len(ranked),
            len(excluded),
        )
