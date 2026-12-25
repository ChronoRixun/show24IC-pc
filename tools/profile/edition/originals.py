"""Check the exact local base assets used by International Classic."""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import tempfile

import cup

HERE = Path(__file__).resolve().parent
TOTAL_BYTES = 577614370
CHUNK = 1024 * 1024


def menu_inventory():
    rows = (HERE / "menu_originals.inc").read_text(encoding="ascii").splitlines()[1:]
    return [
        (path, int(size), digest)
        for path, size, digest in (
            re.fullmatch(r'EDITION_MENU\(\w+, "([^"]+)", (\d+), "([0-9a-f]{64})"\)', line).groups()
            for line in rows
        )
    ]


def inventory():
    recipe = json.loads((HERE / "recipe.json").read_bytes())
    uniforms = json.loads((HERE / "uniforms" / "teams" / "manifest.json").read_bytes())
    banks = [(path, spec["sha256"]) for team in uniforms["teams"].values()
             for path, spec in team["banks"].items()]
    rows = [
        (path, "logos" if path.endswith((".TEX", ".TEX_SMALL")) else "rosters", digest)
        for path, digest in recipe["base"].items()
    ] + [
        (path, "uniforms", digest) for path, digest in [*uniforms["base"].items(), *banks]
    ] + [
        (path, "menus", digest) for path, _, digest in menu_inventory()
    ]
    known = {path: digest for path, _, digest in rows}
    if any(known.get(path, digest) != digest for path, digest in cup.BANKS.items()):
        raise ValueError("the tournament needs another version of an original")
    # The launcher knows four groups. The tournament's files are mostly logos.
    rows += [(path, "logos", digest) for path, digest in cup.BANKS.items() if path not in known]
    if (len(recipe["base"]), len(uniforms["base"]) + len(banks), len(rows)) != (40, 114, 178):
        raise ValueError("unexpected originals inventory size")
    if len({path.casefold() for path, _, _ in rows}) != len(rows):
        raise ValueError("duplicate originals path")
    return sorted(rows)


def inspect(path, expected, output=None):
    size = None
    try:
        st = path.stat()
        if not stat.S_ISREG(st.st_mode):
            return "unreadable", None, size
        size = st.st_size
        file = path.open("rb")
    except (FileNotFoundError, NotADirectoryError):
        return "missing", None, None
    except OSError:
        return "unreadable", None, size
    digest = hashlib.sha256()
    size_read = 0
    with file:
        while True:
            try:
                chunk = file.read(CHUNK)
            except OSError:
                return "unreadable", None, size
            if not chunk:
                break
            digest.update(chunk)
            size_read += len(chunk)
            if output is not None:
                output.write(chunk)
    found = digest.hexdigest()
    return ("good" if found == expected else "changed"), found, size_read


def copy_original(source, target, expected):
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=target.parent, suffix=".tmp", delete=False) as file:
            temporary = Path(file.name)
            result = inspect(source, expected, file)
            if result[0] == "good":
                file.flush()
                os.fsync(file.fileno())
        if result[0] == "good":
            temporary.replace(target)
        return result
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def write_json(path, data):
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, suffix=".tmp", delete=False) as file:
            temporary = Path(file.name)
            file.write((json.dumps(data, ensure_ascii=False) + "\n").encode("utf-8"))
            file.flush()
            os.fsync(file.fileno())
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def inside(path, root):
    return path == root or root in path.parents


def validate_report(report, roots):
    for root in roots:
        real_root = root.resolve()
        if (inside(report, root) or inside(report, real_root)
                or inside(report.resolve(), real_root)
                or inside(report.parent.resolve(), real_root)):
            raise ValueError("report must be outside the game and source folders")


def reject_link(path):
    st = path.lstat()
    if (stat.S_ISLNK(st.st_mode) or
            getattr(st, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT or
            stat.S_ISREG(st.st_mode) and st.st_nlink > 1):
        raise ValueError(f"unsafe link in originals folder: {path}")


def raise_walk_error(error):
    raise error


def validate_store(store, roots):
    canonical = store.resolve()
    for root in roots:
        real_root = root.resolve()
        if (inside(store, root) or inside(root, store)
                or inside(canonical, real_root) or inside(real_root, canonical)):
            raise ValueError("originals folder overlaps the game or source folder")
    try:
        reject_link(store)
    except FileNotFoundError:
        return
    if not store.is_dir():
        raise ValueError(f"originals folder is not a directory: {store}")
    for folder, dirs, files in os.walk(store, onerror=raise_walk_error):
        for name in dirs + files:
            reject_link(Path(folder) / name)


def validate_scan(game, store, source, report, rows):
    roots = (game,) if source is None else (game, source)
    validate_report(report, roots)
    if store is not None:
        validate_store(store, roots)
        managed = [store / rel for rel, _, _ in rows] + [store / "originals.json"]
        real_report = report.resolve()
        if any(inside(real_report, path.resolve()) for path in managed):
            raise ValueError("report overlaps a stored original or its completion marker")


def scan(game, store, rows, total_bytes, *, source=None, collected=None):
    same_source = source is not None and source.resolve() == game.resolve()
    missing = []
    bytes_done = 0
    for done, (rel, group, expected) in enumerate(rows, 1):
        where = game / rel
        target = store / rel if store is not None else None
        saved = inspect(target, expected) if target is not None else None
        if saved and saved[0] == "good":
            available = saved
        else:
            base = (copy_original(where, target, expected) if collected is not None
                    else inspect(where, expected))
            available = base
            if base[0] != "good" and source is not None and not same_source:
                backup = source / rel
                available = (copy_original(backup, target, expected) if collected is not None
                             else inspect(backup, expected))
            if available[0] != "good":
                state, found, size = base
                missing.append(dict(path=rel, group=group, state=state, expected=expected,
                                    found=found, size=size, where=str(where),
                                    source_state=available[0] if source is not None else None))
        if available[0] == "good":
            _, found, size = available
            bytes_done += size
            if collected is not None:
                collected.append(dict(path=rel, sha256=found, size=size))
        print(f"originals {done}/{len(rows)} {bytes_done}/{total_bytes}", flush=True)
    return dict(schema=1, complete=not missing, checked=len(rows), bytes=total_bytes, files=missing)


def check(game, store, report, *, collect=False, source=None):
    rows = inventory()
    validate_scan(game, store, source, report, rows)
    marker = store / "originals.json" if collect else None
    if marker is not None:
        marker.unlink(missing_ok=True)
    collected = [] if collect else None
    result = scan(game, store, rows, TOTAL_BYTES, source=source, collected=collected)
    write_json(report, result)
    if marker is not None and result["complete"]:
        write_json(marker, dict(schema=1, complete=True, bytes=TOTAL_BYTES,
                                files=sorted(collected, key=lambda file: file["path"])))
    return 0 if result["complete"] else 3


def verify_build_store(game, store, out):
    validate_store(store, (game,))
    rows = inventory()
    marker = store / "originals.json"
    try:
        recorded = json.loads(marker.read_bytes())
    except (OSError, ValueError) as error:
        raise ValueError("originals.json is missing or invalid; collect the originals again") from error
    files = []
    for rel, _, expected in rows:
        try:
            size = (store / rel).stat().st_size
        except OSError as error:
            raise ValueError(f"stored original {rel}: {error.strerror}") from error
        files.append(dict(path=rel, sha256=expected, size=size))
    if recorded != dict(schema=1, complete=True, bytes=TOTAL_BYTES, files=files):
        raise ValueError("originals.json does not match the inventory; collect the originals again")
    outputs = [out / "pack.json"]
    outputs.extend(out / "files" / rel for rel, group, _ in rows if group != "menus")
    for path in outputs:
        validate_report(path, (game, store))
        temporary = path.with_name(path.name + ".tmp")
        validate_report(temporary, (game, store))
        try:
            reject_link(temporary)
        except FileNotFoundError:
            pass
    for path, _, expected in menu_inventory():
        state, _, _ = inspect(store / path, expected)
        if state != "good":
            raise ValueError(f"stored original {path}: {state}")
