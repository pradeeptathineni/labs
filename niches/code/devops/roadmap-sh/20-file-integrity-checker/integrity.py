#!/usr/bin/env python3

# 20-file-integrity-checker/integrity.py - Compare log content with a saved baseline.
# Usage: python3 integrity.py init LOG_PATH --baseline BASELINE_PATH

import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import tempfile


# Propagate traversal errors rather than silently omitting unreadable directories
def raise_walk_error(error):
    """Keep an incomplete traversal from becoming a trusted baseline."""
    raise error


# Refuse links and special files instead of following them outside the chosen tree
def snapshot(target):
    """Hash a single regular file or every regular file beneath a directory."""
    if target.is_symlink():
        raise ValueError(f"symlink is unsupported: {target}")
    mode = target.stat().st_mode
    if stat.S_ISREG(mode):
        paths = [target]
        kind = "file"
    elif stat.S_ISDIR(mode):
        paths = []
        kind = "directory"
        for root, directories, files in os.walk(target, onerror=raise_walk_error):
            for name in directories + files:
                path = Path(root) / name
                if path.is_symlink():
                    raise ValueError(f"symlink is unsupported: {path}")
            paths.extend(Path(root) / name for name in files)
    else:
        raise ValueError(f"regular file or directory required: {target}")

    # Detect files changed during hashing; an active writer needs a quiet snapshot
    hashes = {}
    for path in sorted(paths):
        descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(descriptor, "rb") as stream:
            before = os.fstat(stream.fileno())
            if not stat.S_ISREG(before.st_mode):
                raise ValueError(f"regular file required: {path}")
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
            after = os.fstat(stream.fileno())
            if (before.st_size, before.st_mtime_ns, before.st_ctime_ns) != (
                after.st_size, after.st_mtime_ns, after.st_ctime_ns
            ):
                raise ValueError(f"changed while hashing: {path}")
            name = path.name if kind == "file" else path.relative_to(target).as_posix()
            hashes[name] = digest
    return {"version": 1, "target": str(target), "kind": kind, "hashes": hashes}


# Validate stored data before it influences a comparison or update
def load_baseline(path):
    """Require a private, owned regular file with a recognized schema."""
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(descriptor) as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o077:
            raise ValueError("baseline must be an owned regular file with mode 0600")
        record = json.load(stream)
    if (not isinstance(record, dict) or set(record) != {"version", "target", "kind", "hashes"}
            or record["version"] != 1 or record["kind"] not in {"file", "directory"}
            or not isinstance(record["target"], str) or not isinstance(record["hashes"], dict)):
        raise ValueError("unsupported baseline schema")
    for name, digest in record["hashes"].items():
        if (not isinstance(name, str) or not name or not isinstance(digest, str)
                or len(digest) != 64 or any(char not in "0123456789abcdef" for char in digest)):
            raise ValueError("invalid baseline hash entry")
    return record


# Write all hashes together so interruption cannot leave a partial baseline
def save_baseline(path, record, replace):
    """Use a private temporary file and refuse accidental initialization over existing data."""
    descriptor, temporary = tempfile.mkstemp(prefix=".integrity-", dir=path.parent)
    try:
        with os.fdopen(descriptor, "w") as stream:
            json.dump(record, stream, indent=2, sort_keys=True)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        if replace:
            os.replace(temporary, path)
        else:
            os.link(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


# Separate operational failure from detected changes in the command status
def main(argv=None):
    """Return 0 for a match/write, 1 for discrepancies, and 2 for errors."""
    parser = argparse.ArgumentParser(description=__doc__ or "Check log-file content with SHA-256")
    parser.add_argument("command", choices=("init", "check", "update"))
    parser.add_argument("target", type=Path)
    parser.add_argument("--baseline", type=Path, required=True,
                        help="private baseline outside the monitored directory")
    args = parser.parse_args(argv)
    try:
        # Canonical paths bind each baseline to one target, including after deletion
        target = Path(os.path.abspath(args.target))
        if target.is_symlink():
            raise ValueError("target cannot be a symlink")
        target = target.resolve()
        baseline = Path(os.path.abspath(args.baseline))
        if baseline.is_symlink():
            raise ValueError("baseline cannot be a symlink")
        baseline = baseline.parent.resolve() / baseline.name
        parent_info = baseline.parent.stat()
        if parent_info.st_uid != os.getuid() or parent_info.st_mode & 0o077:
            raise ValueError("baseline directory must be owned by you with mode 0700")
        if baseline == target or target in baseline.parents:
            raise ValueError("baseline must be outside the monitored target")
        previous = None
        if args.command != "init":
            previous = load_baseline(baseline)
            if previous["target"] != str(target):
                raise ValueError("baseline belongs to a different target")
        if args.command == "check" and not target.exists():
            print("Missing target:", json.dumps(str(target)))
            return 1
        current = snapshot(target)
        if args.command in {"init", "update"}:
            save_baseline(baseline, current, replace=args.command == "update")
            print("Baseline stored:", baseline)
            return 0
        if previous["kind"] != current["kind"]:
            print("Changed target type")
            return 1

        # Report every added, removed, or changed path in stable order
        old, new = previous["hashes"], current["hashes"]
        changes = 0
        for name in sorted(old.keys() | new.keys()):
            status = "Added" if name not in old else "Missing" if name not in new else "Modified"
            if old.get(name) != new.get(name):
                print(f"{status}: {json.dumps(name)}")
                changes += 1
        if not changes:
            print(f"Unmodified: {len(new)} file(s)")
        return int(bool(changes))
    except (OSError, ValueError) as error:
        print(f"integrity: {error}", file=sys.stderr)
        return 2


# Keep imports usable by focused tests
if __name__ == "__main__":
    sys.exit(main())
