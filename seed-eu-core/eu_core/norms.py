"""Excluded norms check.

Reads docs/norms.md, the table of norms with columns level | entry | status | source | note.
Rows with status `esclusa` must not enter the country packs: excluded() lists them and
violations() reports every value of a pack that cites one.

The check is by keywords, not by meaning. A value violates a row when it equals the row's source
URL or contains one of the row's markers (act numbers, article references, acronyms taken from
the entry text) as a whole word with the same case. A pack that describes an excluded norm in
other words is not caught. Comments in the pack files are not read, only the values.
"""
import os
import re

from eu_core.countries import FIELDS, available, load

_DEFAULT_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    "docs",
    "norms.md",
)

_MARKER_RE = re.compile(r"\d{4}/\d+|\b[A-Z]\d+(?:-\d+)+\b|\b[A-Z]{3,}\b")


def _markers(entry: str) -> list:
    head = entry.split(" - ", 1)[0]
    seen = []
    for m in _MARKER_RE.finditer(head):
        if m.group(0) not in seen:
            seen.append(m.group(0))
    return seen


def excluded(path=None) -> list:
    path = path or _DEFAULT_PATH
    try:
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
    except FileNotFoundError:
        raise FileNotFoundError(f"norms file not found: {path}") from None
    rows = []
    for line in lines:
        line = line.strip()
        if not (line.startswith("|") and line.endswith("|")):
            continue
        cells = [c.strip() for c in line[1:-1].split("|")]
        if len(cells) != 5 or cells[2] != "esclusa":
            continue
        level, entry, _status, source, _note = cells
        rows.append(
            {
                "level": level,
                "entry": entry,
                "source": source,
                "markers": _markers(entry),
            }
        )
    return rows


def _walk(value, path):
    if isinstance(value, str):
        yield path, value
    elif isinstance(value, dict):
        for k, v in value.items():
            yield from _walk(v, f"{path}.{k}" if path else str(k))
    elif isinstance(value, (list, tuple)):
        for i, v in enumerate(value):
            yield from _walk(v, f"{path}[{i}]")


def _field(pack, name):
    return pack.get(name) if isinstance(pack, dict) else getattr(pack, name, None)


def _cites(text: str, row: dict) -> bool:
    if text.strip() == row["source"]:
        return True
    return any(
        re.search(r"(?<![\w/-])" + re.escape(m) + r"(?![\w/-])", text)
        for m in row["markers"]
    )


def violations(packs=None, path=None) -> list:
    if packs is None:
        packs = {cc: load(cc) for cc in available()}
    rows = excluded(path)
    found = set()
    for cc, pack in packs.items():
        for name in FIELDS:
            if name == "code":
                continue
            for where, text in _walk(_field(pack, name), name):
                for row in rows:
                    if _cites(text, row):
                        found.add((cc, where, row["entry"]))
    return [
        {"country": cc, "entry": entry, "where": where}
        for cc, where, entry in sorted(found)
    ]
