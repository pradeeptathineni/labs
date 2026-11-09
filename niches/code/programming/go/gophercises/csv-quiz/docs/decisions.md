# Quiz notes

## 2026-10-12

- Chose `encoding/csv` over splitting strings. Questions can contain quoted commas.
  - Require two fields per row. Reject empty quizzes and blank questions or answers.
  - Load the rows into memory and trim answer whitespace.
- Pass input and output as `io.Reader` and `io.Writer`.
  - [Learn Go with Tests](https://quii.gitbook.io/learn-go-with-tests/go-fundamentals/dependency-injection) uses this approach to check prompts without a real terminal.
  - Wrong answers advance immediately. EOF ends input. Read and write errors reach the caller.
- Four test groups passed on Go 1.27.1, covering eight CSV cases, scoring, stream failures, and command behavior. Race checks and `go vet` passed too.
- Three programming questions in `problems.csv`. The piped sample scored `3/3`.
- Timer work:
  - Start on Enter, with a configurable limit.
  - Interrupt blocked input and retain the score.
  - Check worker cleanup after timeout.

## 2026-11-09

- Finished the timer with a single scanner worker, an unbuffered answer channel, and caller-owned scoring. Closing input and waiting for the worker makes timeout cleanup observable.
- A real command test initially hung on macOS when closing ordinary stdin. The command now explicitly marks a separate stdin descriptor nonblocking before wrapping it with `os.NewFile`. It restores the original terminal flags before exit. See [Go's NewFile contract](https://pkg.go.dev/os#NewFile).
- The deadline begins after the Enter prompt. Late answers cannot win a timer/channel race. One limit covers the whole quiz.
- Input must support cancellation by close; tests use `io.Pipe`, and the command supplies a pollable Unix file. No uncancellable reader is accepted by the public command.
