"""Reconstructed scenario families. No real labels or private catalogue records."""

from itertools import product

from pharmasearch import Catalog

# Eight fully specified labels, five identifiers, ten ambiguities, three
# suggestions and ten abstentions. The exact status and any unique candidate
# are checked, as well as the absence of a selection on every held case.
DECISIONS = (
    ("FR01", "Zefalyne 25 mg", "ambiguous", None),
    ("FR02", "Zefalyne25mg", "ambiguous", None),
    ("FR03", "ZÉFALYNE 25 mg comprimé", "match", "a25"),
    ("FR04", "Zefalyne 35 mg cp", "incompatible", None),
    ("FR05", "Zefalyne 25 µg cp", "incompatible", None),
    ("FR06", "noravelle 50 mg comprimé", "match", "a50"),
    ("FR07", "Zefalyne 25 mg suppo", "match", "a25s"),
    ("FR08", "Zefalyne 25 mg cp lp", "match", "a25x"),
    ("FR09", "Navoryl 25 µg cp", "incompatible", None),
    ("FR10", "noravelle", "ambiguous", None),
    ("FR11", "#a25", "match", "a25"),
    ("FR12", "#a50", "match", "a50"),
    ("FR13", "#b10", "match", "b10"),
    ("FR14", "Lunexil 10 mg/ml suspension buvable", "match", "b10"),
    ("FR15", "Lunexil 50 mg/5 ml susp buv", "match", "b10"),
    ("FR16", "Lunexil 5 mg/5 ml susp buv", "incompatible", None),
    ("FR17", "Lunexil 10 mg/ml solution buvable", "incompatible", None),
    ("FR18", "Zefalyne 0,025 g comprimé", "match", "a25"),
    ("FR19", "Zefalyne 0,025 g", "ambiguous", None),
    ("FR20", "Zefalyne 25 g cp", "incompatible", None),
    ("FR21", "noravelle comprimé", "ambiguous", None),
    ("FR22", "#duo", "match", "duo"),
    ("FR23", "Zefalyne", "ambiguous", None),
    ("FR24", "Zefalina", "ambiguous", None),
    ("ES01", "Navoryl", "review", "c25"),
    ("ES02", "Lunexyl", "review", "b10"),
    ("ES03", "Busco Zefalina 25 mg comprimido", "review", "a25"),
    ("ES04", "Zefalina 25 mg jarabe", "incompatible", None),
    ("ES05", "Zefalina 25 mg supositorio", "match", "a25s"),
    ("ES06", "noravella 25 mg", "ambiguous", None),
    ("ES07", "Zefalina comprimidos", "ambiguous", None),
    ("ES08", "#a25x", "match", "a25x"),
    ("SAFE01", "#absent", "unknown", None),
    ("SAFE02", "Zefalyne 1,000 mg cp", "invalid", None),
    ("SAFE03", "Zefalyne cp", "ambiguous", None),
    ("SAFE04", "zzqx produit inconnu", "unknown", None),
)


def stems():
    for first, last in product(
        ("zari", "wepo", "glin", "bram", "kivu", "lomé", "jefu", "tévi"),
        ("delor", "xavim", "lenur", "poxel"),
    ):
        yield first + last


def panel(stem):
    active = stem + "ine"
    rows = [
        {
            "id": key,
            "name": label,
            "form": form,
            "ingredients": [{"name": component, "strength": f"{value}mg"}],
        }
        for key, label, form, component, value in (
            ("a", stem, "tablet", active, 25),
            ("b", stem, "tablet", active, 50),
            ("c", stem, "suppository", active, 25),
            ("d", stem + "x", "syrup", "bexavelle", 25),
        )
    ]
    return Catalog(
        {"schema": 1, "source": "Invented stress panel", "version": "1", "products": rows}
    )


def scenarios(stem):
    typo = stem[0] + stem[2] + stem[1] + stem[3:-1]
    return (
        ("exact", f"{stem} 25mg cp", "match", "a"),
        ("strength", f"{stem} 50mg cp", "match", "b"),
        ("form", f"{stem} 25mg suppo", "match", "c"),
        ("inn", stem + "ine", "ambiguous", "abc"),
        ("one_edit", f"{stem[:-1]} 25mg cp", "review", "a"),
        ("two_edits", f"{typo} 25mg cp", "review", "a"),
        ("wrong_strength", f"{stem} 75mg cp", "incompatible", ""),
        ("wrong_form", f"{stem} 50mg suppo", "incompatible", ""),
        ("fr_local", f"Qui peut me dépanner avec {stem} 25 mg cp ?", "review", "a"),
        ("en", f"Where can I find {stem} 50 mg tablets?", "review", "b"),
        ("fr_request", f"Je cherche {stem} 25 mg suppo à dispo", "review", "c"),
        ("unknown", "zzqx produit inconnu", "unknown", ""),
    )
