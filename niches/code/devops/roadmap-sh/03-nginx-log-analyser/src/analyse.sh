#!/usr/bin/env bash

# src/analyse.sh - Count requests in default Nginx combined logs.
# Usage: bash src/analyse.sh ACCESS_LOG

set -euo pipefail

# Make ties reproducible and keep unusual filenames out of command options
export LC_ALL=C
if [[ $# -eq 1 && ( "$1" == --help || "$1" == -h ) ]]; then
    printf 'Usage: bash analyse.sh ACCESS_LOG\nTop five addresses, paths, statuses, and user agents in default combined logs.\n'
    exit 0
fi
if [[ $# -ne 1 || ! -f "$1" || ! -r "$1" ]]; then
    printf 'Provide one readable regular log file. See --help.\n' >&2
    exit 1
fi

# Quote boundaries preserve user agents and referrers containing spaces
awk '
# Emit count rows for numeric ranking by the next pipeline stage
function emit(category, counts, value) {
    for (value in counts) printf "%d\t%d\t%s\n", category, counts[value], value
}
{
    fields = split($0, quoted, "\"")
    valid = fields == 7 && $0 !~ /[[:cntrl:]]/ &&
        quoted[1] ~ /^[^ ]+ - [^ ]+ \[[^]]+\] $/ &&
        quoted[3] ~ /^ [1-5][0-9][0-9] ([0-9]+|-) $/ &&
        quoted[5] == " " && quoted[7] == ""

    # Keep the full request target, including its query string
    parts = split(quoted[2], request, " ")
    if (quoted[2] == "-") path = "-"
    else {
        valid = valid && parts == 3 && request[3] ~ /^HTTP\/[0-9.]+$/
        path = request[2]
    }
    if (!valid) {
        printf "Unsupported combined log at line %d\n", NR > "/dev/stderr"
        bad++
        next
    }
    split(quoted[1], prefix, " ")
    split(quoted[3], response, " ")
    addresses[prefix[1]]++
    paths[path]++
    statuses[response[1]]++
    agents[quoted[6]]++
}
END {
    # Refuse a partial ranking rather than hide dropped requests
    if (bad) {
        printf "No report: %d of %d lines unsupported. Check log_format; keep the original file.\n", bad, NR > "/dev/stderr"
        exit 2
    }
    printf "0\t%d\tRequests\n", NR
    emit(1, addresses)
    emit(2, paths)
    emit(3, statuses)
    emit(4, agents)
}' < "$1" |
    sort -t "$(printf '\t')" -k1,1n -k2,2nr -k3,3 |
    awk -F '\t' '
    # Show five rows per category, breaking equal counts by byte order
    BEGIN {
        titles[1] = "Addresses"
        titles[2] = "Paths"
        titles[3] = "Statuses"
        titles[4] = "User agents"
    }
    $1 == 0 { printf "Requests: %d\n", $2; next }
    $1 != category { category = $1; shown = 0; printf "\n%s (top 5):\n", titles[category] }
    shown++ < 5 { printf "%s - %d requests\n", $3, $2 }
    '
