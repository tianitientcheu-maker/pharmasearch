"""Read original French CIS labels into a review queue, outside the search index."""

import re
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from .corpus import CorpusError


@dataclass(frozen=True, slots=True)
class SourceLabel:
    cis: str
    name: str
    form: str
    updated: date
    source: str = "https://base-donnees-publique.medicaments.gouv.fr/"


def read_cis(
    path: str | Path, *, updated: date, encoding: str = "cp1252"
) -> Iterator[SourceLabel]:
    """Stream the headerless, 12-column CIS_bdpm.txt file, preserving source fields."""
    if type(updated) is not date or encoding not in ("cp1252", "utf-8-sig"):
        raise ValueError("invalid_source_options")
    seen = set()
    with Path(path).open("r", encoding=encoding, newline="") as stream:
        try:
            while line := stream.readline(16385):
                row = line.rstrip("\r\n").split("\t")
                if (
                    len(line) > 16384
                    or len(row) != 12
                    or not re.fullmatch("[0-9]{8}", row[0])
                    or row[0] in seen
                    or not row[1].strip()
                    or not row[2].strip()
                ):
                    raise CorpusError("invalid_cis_row")
                seen.add(row[0])
                yield SourceLabel(row[0], row[1], row[2], updated)
        except UnicodeDecodeError:
            raise CorpusError("invalid_cis_encoding") from None
    if not seen:
        raise CorpusError("empty_cis_file")
