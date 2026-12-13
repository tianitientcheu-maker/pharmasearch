"""Strict, local-only catalogue input. The source owns the meaning of its labels."""

import json
from dataclasses import dataclass
from pathlib import Path

from .normalization import (
    _IDENTIFIER,
    Strength,
    form_code,
    normalize,
    parse_query,
    parse_strength,
)

MAX_BYTES = 16 * 1024 * 1024


class CorpusError(ValueError):
    """Validation error. Messages deliberately omit user-supplied values."""


@dataclass(frozen=True, slots=True)
class Ingredient:
    name: str
    aliases: tuple[str, ...]
    strength: Strength
    label: str


@dataclass(frozen=True, slots=True)
class Product:
    id: str
    name: str
    aliases: tuple[str, ...]
    form: str
    ingredients: tuple[Ingredient, ...]


@dataclass(frozen=True, slots=True)
class Corpus:
    version: str
    source: str
    products: tuple[Product, ...]


def _check(condition: bool) -> None:
    if not condition:
        raise CorpusError("invalid_corpus")


def _fields(item, required, optional=()):
    _check(
        isinstance(item, dict) and set(required) <= item.keys() <= set(required).union(optional)
    )


def _label(value):
    _check(isinstance(value, str) and value == value.strip() and 0 < len(value) <= 128)
    _check(value.isprintable())
    return value


def _names(data):
    aliases = data.get("aliases", [])
    _check(isinstance(aliases, list) and len(aliases) <= 16)
    names = [_label(s) for s in [data["name"], *aliases]]
    keys = set()
    for name in names:
        query = parse_query(name)
        _check(not query.sentence and not query.identifier and not query.form)
        _check(len(query.terms) == 1 and query.terms[0].strength is None)
        _check(query.terms[0].name == normalize(name).replace("-", " ").replace("'", " "))
        keys.add(query.terms[0].name)
    _check(len(keys) == len(names))
    return names[0], tuple(aliases), keys


def _product(data):
    _fields(data, ("id", "name", "form", "ingredients"), ("aliases",))
    identifier = _label(data["id"])
    _check(_IDENTIFIER.fullmatch(identifier) is not None)
    name, aliases, _ = _names(data)
    form = form_code(data["form"])
    parts = data["ingredients"]
    _check(isinstance(parts, list) and 1 <= len(parts) <= 4)
    ingredients = []
    seen = set()
    for part in parts:
        _fields(part, ("name", "strength"), ("aliases",))
        ingredient, synonyms, keys = _names(part)
        _check(seen.isdisjoint(keys))
        seen.update(keys)
        label = _label(part["strength"])
        ingredients.append(Ingredient(ingredient, synonyms, parse_strength(label), label))
    return Product(identifier, name, aliases, form, tuple(ingredients))


def validate(data: dict) -> Corpus:
    _fields(data, ("schema", "version", "source", "products"))
    _check(type(data["schema"]) is int and data["schema"] == 1)
    version = _label(data["version"])
    source = _label(data["source"])
    rows = data["products"]
    _check(isinstance(rows, list) and 1 <= len(rows) <= 50000)
    unique = {}
    for number, item in enumerate(rows, 1):
        try:
            row = _product(item)
            _check(row.id not in unique)
        except ValueError:
            raise CorpusError(f"invalid_product_{number}") from None
        unique[row.id] = row
    return Corpus(version, source, tuple(unique.values()))


def _unique(pairs):
    obj = dict(pairs)
    _check(len(obj) == len(pairs))
    return obj


def read(path: str | Path) -> dict:
    with Path(path).open("rb") as file:
        buf = file.read(MAX_BYTES + 1)
    _check(len(buf) <= MAX_BYTES)
    try:
        return json.loads(buf.decode("utf-8-sig"), object_pairs_hook=_unique)
    except (ValueError, RecursionError):
        raise CorpusError("invalid_json") from None
