"""Refresh the edition's exact roster copy and its line-ending-neutral hash."""
import hashlib
import json
from pathlib import Path


from edition_paths import RUNTIME as HERE

SOURCE = HERE.parents[2] / "data/rosters/rosters-r2.json"


def main():
    data = SOURCE.read_bytes()
    if json.loads(data)["revision"] != "r2":
        raise ValueError("expected roster revision r2")
    path = HERE / "recipe.json"
    text = path.read_text(encoding="utf-8")
    old = json.loads(text)["roster_sha256"]
    new = hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()
    (HERE / SOURCE.name).write_bytes(data)
    if old != new:
        path.write_bytes(text.replace(old, new, 1).encode("utf-8"))


if __name__ == "__main__":
    main()
