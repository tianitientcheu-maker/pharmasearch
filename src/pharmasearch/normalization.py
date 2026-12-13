"""Parse a constrained label grammar. Never discard an unrecognised quantity."""

import re
import unicodedata
from dataclasses import dataclass
from fractions import Fraction

_FORMS = {
    "tablet": "tablet|tablets|tab|tabs|cp|cpr|comprimes|comprime|comprimido|comprimidos|tableta|tabletas",
    "extended_tablet": "cp lp|comprime lp|extended release tablet|tablet xr|tablet er|comprimido de liberacion prolongada",
    "effervescent_tablet": "cp eff|comprime effervescent|effervescent tablet|comprimido efervescente",
    "capsule": "gelule|gelules|capsule|capsules|capsula|capsulas|caps",
    "syrup": "sirop|syrup|jarabe",
    "suppository": "suppo|suppositoire|suppositoires|suppository|suppositories|supositorio",
    "oral_solution": "solution buvable|sol buv|oral solution|solucion oral",
    "oral_suspension": "suspension buvable|susp buv|oral suspension|suspension oral",
    "cream": "creme|cream|crema",
    "ointment": "pommade|ointment|pomada",
    "gel": "gel",
    "eye_drops": "collyre|eye drops|colirio",
    "patch": "patch|parche",
}
_FORM_INDEX = {word: code for code, terms in _FORMS.items() for word in terms.split("|")}
_FORM_SUFFIXES = sorted(_FORM_INDEX, key=len, reverse=True)
_MASS = {"g": 1000, "mg": 1, "mcg": Fraction(1, 1000), "ug": Fraction(1, 1000)}
_VOLUME = {"l": 1000, "ml": 1}
_NUM = r"(?:0|[1-9][0-9]{0,7})(?:[.,][0-9]{1,6})?"
_MEASURE = re.compile(rf"({_NUM}) *(mg|g|mcg|ug|ui|iu)(?: */ *(?:({_NUM}) *)?(ml|l))?")
_PERCENT = re.compile(rf"({_NUM}) *% *(m/m|w/w|m/v|w/v|v/v)")
_PREFIX = re.compile(
    r"^(?:(?:bonjour|hello|hola),? )?"
    r"(?:je cherche|je recherche|avez[- ]vous|qui peut me depanner avec|qui a|"
    r"where can i find|do you have|i am looking for|busco|tiene|donde encuentro) "
)
_SUFFIX = re.compile(r" (?:a dispo|s[' ]il vous plait|svp|please|por favor)$")
_IDENTIFIER = re.compile(r"[a-z0-9][a-z0-9._:-]{0,47}")


@dataclass(frozen=True, slots=True)
class Strength:
    """Exact value in mg, IU or percent. A volume denominator is always per mL."""

    value: Fraction
    unit: str
    basis: str


@dataclass(frozen=True, slots=True)
class Term:
    name: str
    strength: Strength | None


@dataclass(frozen=True, slots=True)
class Query:
    terms: tuple[Term, ...] = ()
    form: str | None = None
    identifier: str | None = None
    sentence: bool = False


def normalize(text: str) -> str:
    """Accent/case folding with a strict 256-character input budget."""
    if not isinstance(text, str) or not 1 <= len(text) <= 256:
        raise ValueError("invalid_length")
    if any(unicodedata.category(ch).startswith("C") for ch in text):
        raise ValueError("unsupported_character")
    folded = unicodedata.normalize("NFD", text.casefold())
    letters = []
    for char in folded:
        if unicodedata.category(char) == "Mn":
            if (
                not letters
                or not letters[-1].isalpha()
                or char not in "\u0300\u0301\u0302\u0303\u0308\u030a\u0327"
            ):
                raise ValueError("unsupported_mark")
        else:
            letters.append(char)
    folded = "".join(letters)
    folded = folded.translate(
        str.maketrans({"œ": "oe", "æ": "ae", "μ": "u", "’": "'", "‑": "-", "‐": "-"})
    )
    folded = " ".join(folded.split())
    if not folded or not re.fullmatch(r"[a-z0-9 .,'/?%+:#_-]+", folded):
        raise ValueError("unsupported_character")
    return folded


def _name(text: str) -> str:
    if len(text) > 64 or not re.fullmatch(r"[a-z]+(?:[ '-][a-z]+)*", text):
        raise ValueError("invalid_name")
    key = re.sub("[-']", " ", text)
    if len(key.replace(" ", "")) < 3:
        raise ValueError("short_name")
    return key


def form_code(text: str) -> str:
    """Return a supported canonical form or reject the label."""
    key = normalize(text)
    if key in _FORMS:
        return key
    if key not in _FORM_INDEX:
        raise ValueError("unknown_form")
    return _FORM_INDEX[key]


def _quantity(text: str) -> Fraction:
    whole, _, decimal = text.replace(",", ".").partition(".")
    if len(decimal) == 3 and whole != "0":
        raise ValueError("ambiguous_separator")
    value = Fraction(text.replace(",", "."))
    if value <= 0:
        raise ValueError("nonpositive_quantity")
    return value


def parse_strength(text: str) -> Strength:
    """Compare like dimensions only. Percent needs an explicit basis."""
    text = normalize(text)
    if percent := _PERCENT.fullmatch(text):
        amount, basis = percent.groups()
        return Strength(_quantity(amount), "%", basis.replace("w", "m"))
    match = _MEASURE.fullmatch(text)
    if not match:
        raise ValueError("unsupported_strength")
    amount, unit, volume, denominator = match.groups()
    value = _quantity(amount) * _MASS.get(unit, 1)
    dimension = "mg" if unit in _MASS else "iu"
    if denominator:
        return Strength(
            value / (_quantity(volume or "1") * _VOLUME[denominator]), dimension, "per_ml"
        )
    return Strength(value, dimension, "label")


def _term(part: str) -> Term:
    match = re.search("[0-9]", part)
    if not match:
        return Term(_name(part), None)
    before = part[: match.start()].rstrip()
    return Term(_name(before), parse_strength(part[match.start() :]))


def parse_query(text: str) -> Query:
    """Understand one phrase, a label, a named combination or a #record-id."""
    body = normalize(text)
    if body.startswith("#"):
        if not text.isascii() or not _IDENTIFIER.fullmatch(body[1:]):
            raise ValueError("invalid_identifier")
        return Query(identifier=body[1:])
    if body.endswith("?"):
        body = body[:-1].rstrip()
    body, prefix = _PREFIX.subn("", body)
    body, suffix = _SUFFIX.subn("", body)
    # Only split compressed labels at an explicit quantity + supported unit.
    body = re.sub(
        r"(?<=[0-9])(mcg|ug|mg|g|iu|ui)(?=cp$|cpr$|tabs?$|caps$|suppo$)", r"\1 ", body
    )
    body = re.sub(r" (cp|cpr|tab|caps|suppo)\.$", r" \1", body)
    if re.search(
        r"\b(?:pas|sans|sauf|ni|non|no|not|without|and|et|ou|or|y|sin|except)\b", body
    ):
        raise ValueError("unsupported_context")
    form = None
    for word in _FORM_SUFFIXES:
        if body.endswith(" " + word):
            form = _FORM_INDEX[word]
            body = body[: -len(word)].rstrip()
            break
    parts = body.split("+")
    if len(parts) > 4:
        raise ValueError("too_many_components")
    terms = tuple(_term(part.strip()) for part in parts)
    if len({term.name for term in terms}) != len(terms):
        raise ValueError("duplicate_component")
    return Query(terms, form, sentence=bool(prefix or suffix))
