# Nginx Log Analyser

Source: [roadmap.sh](https://roadmap.sh/projects/nginx-log-analyser)

## Exercise definition

Read the [original exercise definition](https://roadmap.sh/projects/nginx-log-analyser).

## Solution

Use Bash, POSIX awk, and sort on a local file. Python 3 is needed only for the tests. No server or extra package is required.

From the repository root:

```bash
lab=niches/code/devops/roadmap-sh/03-nginx-log-analyser
bash "$lab/src/analyse.sh" "$lab/tests/sample-access.txt"
bash "$lab/src/analyse.sh" "$lab/tests/sample-access.txt" | diff - "$lab/tests/expected.txt"
```

The first command prints four rankings for ten requests. The second prints nothing and returns 0 when the entire report matches [the expected output](tests/expected.txt). The sample contains only locally made-up records and reserved example addresses.

- `192.0.2.1` has three requests. `/` has three and `/health` has two.
- Status `200` occurs six times, `404` twice, and `302` and `500` once each.
- `Browser One` and `Example Bot` each occur three times. Their alphabetical order breaks the tie.
- Only five entries appear per category, even when more exist. A category with fewer entries shows all of them.

### How the report works

[The script](src/analyse.sh) separates quoted fields before reading their contents. Splitting every field on spaces would break a user agent such as `Browser One`. Awk counts each category, sort orders counts from highest to lowest, and a second awk step displays five rows per category. `LC_ALL=C` makes ties use the same byte order across locales.

Request targets include query strings. `/api?q=one` and `/api?q=two` are separate entries. Addresses are log values, not a count of people or a claim about proxies. Each record counts as one request.

### Change one input

Add one copy of the first request to a disposable file:

```bash
work=$(mktemp -d)
cp "$lab/tests/sample-access.txt" "$work/access.txt"
head -n 1 "$lab/tests/sample-access.txt" >> "$work/access.txt"
bash "$lab/src/analyse.sh" "$work/access.txt"
rm -r "$work"
```

The total becomes 11. `192.0.2.1`, `/`, and `Browser One` each become four requests, and `200` becomes seven. The original sample is unchanged.

### Errors and recovery

- A missing or unreadable regular file returns 1. Check the path and file permissions. `--help` prints usage.
- Unsupported records return 2 with their line numbers and a rejected/total count. No partial ranking is printed. Keep the original file and check its `log_format` before changing anything.
- An empty file prints `Requests: 0` and returns 0.
- This handles default Nginx combined logs with default escaping, a single-token remote user, statuses 100–599, and ordinary three-part HTTP request lines or `-`. JSON, custom extra fields, raw control characters, and malformed request lines are rejected. Escaped values stay escaped in the report.
- Nginx supports other formats and escaping modes. See its [log-format documentation](https://nginx.org/en/docs/http/ngx_http_log_module.html#log_format). Convert a copy deliberately or extend the parser for that exact format rather than hiding rejected lines.
- Counts use memory for distinct values and sort needs temporary disk space. This exercise was qualified with small synthetic inputs. It is not a large-log performance result or a live-server diagnosis.

### Checks

```bash
python3 -m unittest discover -s "$lab/tests" -v
```

The focused checks compare the complete sample output, keep the input unchanged, exercise the top-five cutoff and ties, reject malformed records without a partial report, and cover empty/missing files and escaped user agents.

On 2026-11-05, all four tests, Bash syntax, the literal reader commands from a fresh lab copy, the 11-request variation, and malformed-input refusal/recovery passed on macOS 26.7.1 with Bash 5.3.3, awk 20200816, and Python 3.12.10. These were local synthetic-data checks. Linux, hosted CI, live traffic, and learning usefulness were not checked.

The linked roadmap.sh exercise supplies the goal. This implementation, sample, and checks are original local work. No upstream sample log or challenge prose was copied. The previously completed archive exercise remains separate.

## Takeaways

## Applications
