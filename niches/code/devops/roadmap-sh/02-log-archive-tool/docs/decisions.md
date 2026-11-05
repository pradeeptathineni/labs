# Archive notes

- **Started with the archive tools already in Python (2026-10-11)**
  - A shell script could call `tar`, but Python's built-in tools also handle paths and temporary files without extra commands or packages.
  - Keep the original logs. Removing or rotating them isn't needed for this tool.

- **Kept archives separate from logs (2026-10-11)**
  - An archive inside the log folder could include earlier archives or its own unfinished file.
  - Require the archive folder to be outside the log folder, including when a path uses a link.
  - Include the UTC date and time in each filename, with a short unique ending so repeated runs don't replace each other.

- **Saved the archive before recording it (2026-10-11)**
  - Write to a temporary file first. Give the finished file its final name without replacing an existing archive.
  - Used a hard link for that final step. A filesystem without hard-link support will return an error, keeping the original logs untouched.
  - Record the successful archive afterward. If that entry fails, keep the archive and report where it was saved.
  - Python's [archive tools](https://docs.python.org/3.11/library/tarfile.html) and [temporary files](https://docs.python.org/3.11/library/tempfile.html) cover the file work without another library.

- **Checked Mac paths as they actually resolve (2026-10-11)**
  - The first test run had five passes and one failure. On macOS, `/var` resolves to `/private/var`, so one path comparison was wrong.
  - Fixed the test to resolve its temporary folder too. The script already handled that path correctly.

- **Kept saved logs out of Git (2026-10-11)**
  - Review showed that the default output folder could be added to the repository.
  - Added two ignore paths for runs from the lab folder or repository root. Other labs and their files keep their existing rules.
  - Used cron for the scheduling example. A new scheduler or automatic setup wasn't needed.

## Checks, 2026-10-11

- All six tests passed on macOS with Python 3.12.10 and BSD tar 3.5.3, and on Debian 12 with Python 3.11.2 and GNU tar 1.34.
- The tests open a real archive with `tar`, check repeat runs and path errors, and test cleanup after write failures.
- Linux tests used the existing Docker image with no network access, a read-only source folder, and temporary output. No system logs were read or changed.
- [GitHub Actions](https://github.com/pradeeptathineni/labs/actions/runs/38195854988) passed at `1597696`.
- A direct command run saved a sample log. Restoring it with `tar` produced the same contents, and the original stayed in place.

## Restore check, 2026-11-04

- The tool and six tests were already complete at `8faca8a236dbdfed02386061ad5c1993c4dc9f13`. Added a runnable restore exercise rather than another archive implementation.
- Reused Python's existing archive command and the installed Bash, `tar`, `cmp`, and `diff`. No dependency, copied challenge text, or new service was needed.
- The command makes four synthetic files, including hidden, nested, empty, and spaced names. It restores all four and compares them with an untouched copy.
- A second run adds a line. The check compares that restore with the changed source and verifies the earlier archive's bytes stayed unchanged.
- An expected failed command writes output inside the source. It returned nonzero with `Choose an archive folder outside the log folder`. A sibling output folder then restored successfully.
- Six existing tests passed. The restore command and a cold rerun from a fresh lab copy passed, each with three PASS messages. Bash syntax passed.
- Environment: macOS 26.7.1 (25G241), Python 3.12.10, Bash 5.3.3, bsdtar 3.5.3 / libarchive 3.7.4, Git 2.55.0, jsonschema 4.26.0.
- The original 2026-10-11 completion date stays intact. These checks cover disposable local files on this Mac. They do not prove Linux behavior, recovery after power loss, concurrent writers, untrusted extraction, or learning outcomes.
- Added the restore check to the two existing hosted workflow gates. Their current results must be checked separately from the local results.
- The metadata suite first ran 27 tests with two failures under system Python: missing `markdown_it` and DevRoadmaps parser prerequisites. Both failed tests passed under the existing `.meta/build/venv`, which has the declared importer dependencies. No packages were installed.
