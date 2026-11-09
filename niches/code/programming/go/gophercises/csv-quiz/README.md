# CSV Quiz

## Exercise definition

[Gophercises Quiz Game](https://github.com/gophercises/quiz/blob/82fe91a9fa4711f2c3f751fd66b2b94fd8894d0e/README.md)

Build a CSV quiz, then add a timer that interrupts an unanswered question.

## Solution

From this lab folder:

```bash
go run ./src -csv problems.csv -limit 30
printf '\nencoding/csv\nstdout\n1\n' | go run ./src
go test -race ./...
go vet ./...
```

- Each CSV row contains a question and answer. Quoted commas work, and answer whitespace is ignored.
- One answer per line. EOF ends the quiz, with unanswered questions included in the total.
- The sample answers above print `Correct: 3/3`.
- Press Enter to start a 30-second timer. `-limit` accepts positive seconds up to 86400, including fractions.
- Timeout interrupts an unanswered question and preserves the score. The command owns its input stream.
- The command uses Unix file descriptors and `/dev/stdin`; macOS and Linux are intended platforms. Windows is unsupported.

On 2026-11-09, Go race tests and vet passed on macOS with Go 1.27.1. A built-command check held stdin open after one correct answer and exited with `Correct: 1/3` after a 0.1-second limit. The piped full quiz scored `3/3`. The timeout test checks worker cleanup with a blocked pipe.

Run `python3 tests/command_test.py` to repeat the real stdin timeout and full-score checks. No optional shuffle mode is included.

[Decisions](docs/decisions.md)

## Takeaways

## Applications
