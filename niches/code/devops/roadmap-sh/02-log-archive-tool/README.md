# Log Archive Tool

## Exercise definition

[Log Archive Tool on roadmap.sh](https://roadmap.sh/projects/log-archive-tool)

## Solution

- Use Python 3.9 or newer on macOS or Linux. No extra Python packages are needed.

```sh
./src/log-archive /path/to/logs
./src/log-archive /path/to/logs /path/to/saved-archives
./src/log-archive --help
```

- The default output folder is `archives` in the current folder. It must be outside the log folder.
- Git ignores that output when running from this lab folder or the repository root. Keep other archive folders outside the repository.
- Each archive is named `logs_archive_DATE_TIME_ID.tar.gz`, with UTC time and a short unique ending.
- The command prints the saved file's full path and appends its date, time, and filename to `archive.log` in the output folder.
- Original logs stay in place. Hidden files and subfolders are included, and links are saved as links.
- New archive files are readable only by their owner. Use an archive folder you control.
- The archive folder must allow hard links (two names for one file). This lets the finished file get its final name without replacing another archive.
- An error returns a nonzero exit code. Unfinished archive files are removed.
- If writing `archive.log` fails after the archive is saved, the error includes its path. The archive is kept, and the command still returns an error.
- Pause log writes for a consistent copy. Files are read one after another, so this is not a backup of one exact moment.

```sh
python3 -m unittest discover -s tests -v
```

### Try a full restore

From the repository root, run this in Bash. It uses Python 3.9+, `tar`, `diff`, and `mktemp`, already available on the tested Mac. All inputs are made-up logs in a temporary folder. No system logs, credentials, or services are used.

```bash
bash niches/code/devops/roadmap-sh/02-log-archive-tool/tests/check-restore.sh
```

Expected PASS lines (the deliberate refusal also prints an error):

```text
PASS: restored hidden, nested, empty, and spaced filenames
PASS: later changes leave the first archive unchanged
PASS: unsafe output rejected; recovery archive restored
```

Read [the restore steps](tests/check-restore.sh) before running them. The script makes a sample folder, calls the existing tool, restores with `tar`, and compares every sample file with `diff`. A second archive includes a new log line while the first keeps its original bytes. Finally, it tries an output folder inside the logs, checks the refusal, and recovers with an output folder outside them.

- A successful run returns 0 and removes only its temporary workspace. A failed run returns nonzero and prints the retained workspace path for inspection.
- If Python or `tar` is missing, install it through your normal tool setup and rerun. No packages are installed by this exercise.
- For “outside the log folder,” choose a sibling output folder, as the recovery step does.
- For “archive.log could not be updated,” the archive already exists. Inspect the path in the error and fix the history destination before creating another archive. Do not assume the first archive was lost.
- For a comparison failure, inspect the retained source and restored folders. Do not use live logs that are still changing.
- Extract only this exercise's trusted, self-created archive into a fresh directory. This path does not qualify extraction of untrusted archives or a production backup policy.

The original exercise remains linked above. The implementation and restore example are local work, with no copied upstream challenge text. [Verification and limits](docs/decisions.md#restore-check-2026-11-04) records the tested environment.

### Nightly archive

At 1 AM in the machine's local time, using installed paths:

```cron
0 1 * * * /path/to/python3 /path/to/log-archive /path/to/logs /path/to/saved-archives
```

- No schedule is installed by the script. Archive filenames still use UTC.

[Decisions and checks](docs/decisions.md)

## Takeaways

## Applications
