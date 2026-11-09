# File Integrity Checker

Source: [roadmap.sh](https://roadmap.sh/projects/file-integrity-checker)

## Exercise definition

Read the [original exercise definition](https://roadmap.sh/projects/file-integrity-checker).

## Solution

A Python 3.11+ command hashes a single file or all regular files recursively under a directory. It uses the standard library's [SHA-256 implementation](https://docs.python.org/3.12/library/hashlib.html). No log contents are saved in the baseline.

From the repository root, try this on disposable logs:

```bash
lab=niches/code/devops/roadmap-sh/20-file-integrity-checker
work=$(mktemp -d)
mkdir "$work/logs"
printf 'request accepted\n' > "$work/logs/app.log"
python3 "$lab/integrity.py" init "$work/logs" --baseline "$work/baseline.json"
python3 "$lab/integrity.py" check "$work/logs" --baseline "$work/baseline.json"
printf 'request changed\n' > "$work/logs/app.log"
python3 "$lab/integrity.py" check "$work/logs" --baseline "$work/baseline.json"
# After investigating the change, explicitly accept a new baseline
python3 "$lab/integrity.py" update "$work/logs" --baseline "$work/baseline.json"
python3 "$lab/integrity.py" check "$work/logs" --baseline "$work/baseline.json"
rm -r "$work"
```

The first check reports `Unmodified: 1 file(s)`. The second reports `Modified: "app.log"` and exits 1. The last check matches the manually updated baseline. A file target works with the same commands, using its own baseline.

- `init` refuses to overwrite an existing baseline. `update` explicitly replaces the complete snapshot for that target, including additions and removals.
- Exit 0 means a matching check or a successful write. Exit 1 means discrepancies. Exit 2 means invalid arguments, unreadable files or an unsafe/corrupt baseline. Failed checks never update the baseline.
- The baseline must live outside the monitored tree in an existing, user-owned directory with mode 0700. It is created with mode 0600. Writes use a private temporary file and atomic installation. No system directories or permissions are changed by the command.
- Every regular file counts, regardless of extension. Added, missing and modified paths appear in sorted order; names are JSON-escaped so embedded newlines cannot forge report lines. Symlinks and special files are refused. Empty directories are valid.
- A hash mismatch shows different bytes, not proof of tampering. Normal log growth and rotation also change results. Hash a quiet directory or a filesystem snapshot. Detected changes during a file read fail the operation, but this is not a transactional snapshot of the whole tree.
- The baseline is the trust anchor. Protect it separately and investigate before `update`. This local tool cannot detect an attacker who can replace both logs and baseline, authenticate the baseline, or defend against adversarial concurrent path replacement. It does not monitor continuously or copy evidence elsewhere.

### Checks

```bash
python3 -m unittest discover -s "$lab/tests" -v
```

On 2026-11-09, five command-level tests passed on macOS with Python 3.12.10. They cover the complete lifecycle, the SHA-256 `abc` vector, nested additions/removals, a single file, missing targets, changed target type, empty trees, private baseline mode, corrupt schemas, links and FIFOs. All data lives in disposable directories. Live application logs and Linux were not exercised.

The linked exercise supplies the requirements. No upstream code or sample logs were copied.


## Takeaways

## Applications
