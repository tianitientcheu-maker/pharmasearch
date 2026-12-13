"""Local label lookup for human review. No medical or availability decision."""

from .corpus import Corpus, CorpusError, Ingredient, Product
from .normalization import (
    Query,
    Strength,
    Term,
    form_code,
    normalize,
    parse_query,
    parse_strength,
)
from .search import Candidate, Catalog, Exclusion, Result

__all__ = [
    "Candidate",
    "Catalog",
    "Corpus",
    "CorpusError",
    "Exclusion",
    "Ingredient",
    "Product",
    "Query",
    "Result",
    "Strength",
    "Term",
    "form_code",
    "normalize",
    "parse_query",
    "parse_strength",
]
