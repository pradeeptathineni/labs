// src/quiz.go - Run a timed CSV quiz
// Usage: go run ./src [-csv path] [-limit seconds]

package main

// Use the standard CSV reader and text cleanup
import (
	"bufio"
	"encoding/csv"
	"errors"
	"flag"
	"fmt"
	"io"
	"math"
	"os"
	"strings"
	"syscall"
	"time"
)

// Keep each prompt with its expected answer
type question struct {
	text   string
	answer string
}

// Read two-field rows and reject incomplete questions
func readQuiz(input io.Reader) ([]question, error) {

	// Let the CSV reader handle quoted commas and column counts
	reader := csv.NewReader(input)
	reader.FieldsPerRecord = 2
	rows, err := reader.ReadAll()
	if err != nil {
		return nil, fmt.Errorf("read quiz: %w", err)
	}
	if len(rows) == 0 {
		return nil, fmt.Errorf("quiz is empty")
	}

	// Keep prompt text and clean up the expected answers
	questions := make([]question, 0, len(rows))
	for index, row := range rows {
		if strings.TrimSpace(row[0]) == "" || strings.TrimSpace(row[1]) == "" {
			return nil, fmt.Errorf("row %d needs a question and answer", index+1)
		}
		questions = append(questions, question{row[0], strings.TrimSpace(row[1])})
	}
	return questions, nil
}

// Ask questions until input ends or the deadline expires
// Closing input must unblock Read; ownership transfers to this function
func askQuiz(questions []question, input io.ReadCloser, output io.Writer, limit time.Duration) (int, error) {
	answers := bufio.NewScanner(input)
	if _, err := fmt.Fprintln(output, "Press Enter to start."); err != nil {
		input.Close()
		return 0, err
	}
	if !answers.Scan() {
		input.Close()
		return 0, answers.Err()
	}

	// One worker owns the scanner, while the caller owns scoring and output
	lines := make(chan string)
	done := make(chan struct{})
	stopped := make(chan struct{})
	go func() {
		defer close(stopped)
		defer close(lines)
		for answers.Scan() {
			select {
			case lines <- answers.Text():
			case <-done:
				return
			}
		}
	}()
	defer func() {
		close(done)
		input.Close()
		<-stopped
	}()
	timer := time.NewTimer(limit)
	defer timer.Stop()
	deadline := time.Now().Add(limit)
	correct := 0
	for index, item := range questions {
		if _, err := fmt.Fprintf(output, "Question %d: %s\n", index+1, item.text); err != nil {
			return correct, fmt.Errorf("write question: %w", err)
		}
		select {
		case <-timer.C:
			return correct, nil
		case answer, ok := <-lines:
			// Expired answers cannot win a select race with the timer
			if !time.Now().Before(deadline) {
				return correct, nil
			}
			if !ok {
				return correct, answers.Err()
			}
			if strings.TrimSpace(answer) == item.answer {
				correct++
			}
		}
	}
	return correct, nil
}

// Parse the CSV option, run the quiz, and return a command status
func run(args []string, input io.ReadCloser, output, errorOutput io.Writer) int {

	// Use Go's flag parser and keep its messages out of quiz output
	flags := flag.NewFlagSet("quiz", flag.ContinueOnError)
	flags.SetOutput(errorOutput)
	limit := flags.Float64("limit", 30, "time limit in seconds (positive)")
	filename := flags.String("csv", "problems.csv", "quiz CSV path")
	if err := flags.Parse(args); err != nil {
		if errors.Is(err, flag.ErrHelp) {
			return 0
		}
		return 2
	}
	if math.IsNaN(*limit) || math.IsInf(*limit, 0) || *limit <= 0 || *limit > 86400 {
		fmt.Fprintln(errorOutput, "limit must be greater than zero and at most 86400 seconds")
		return 2
	}
	if flags.NArg() != 0 {
		fmt.Fprintln(errorOutput, "usage: quiz [-csv path] [-limit seconds]")
		return 2
	}

	// Keep the CSV file owned by this command, including error paths
	file, err := os.Open(*filename)
	if err != nil {
		fmt.Fprintln(errorOutput, "quiz:", err)
		return 1
	}
	defer file.Close()
	questions, err := readQuiz(file)
	if err != nil {
		fmt.Fprintln(errorOutput, "quiz:", err)
		return 1
	}

	// Start after Enter and report the score against all questions
	correct, err := askQuiz(questions, input, output, time.Duration(*limit*float64(time.Second)))
	if err != nil {
		fmt.Fprintln(errorOutput, "quiz:", err)
		return 1
	}
	if _, err := fmt.Fprintf(output, "Correct: %d/%d\n", correct, len(questions)); err != nil {
		fmt.Fprintln(errorOutput, "quiz:", err)
		return 1
	}
	return 0
}

// Use the real command streams when called from the terminal
func main() {
	// Preserve the terminal flags because /dev/stdin may share its file description
	originalFlags, _, errno := syscall.Syscall(syscall.SYS_FCNTL, os.Stdin.Fd(), syscall.F_GETFL, 0)
	if errno != 0 {
		fmt.Fprintln(os.Stderr, "quiz:", errno)
		os.Exit(1)
	}
	// A nonblocking descriptor lets Go cancel a pending read on macOS and Linux
	descriptor, err := syscall.Open("/dev/stdin", syscall.O_RDONLY|syscall.O_NONBLOCK, 0)
	if err != nil {
		fmt.Fprintln(os.Stderr, "quiz:", err)
		os.Exit(1)
	}
	if err := syscall.SetNonblock(descriptor, true); err != nil {
		syscall.Close(descriptor)
		fmt.Fprintln(os.Stderr, "quiz:", err)
		os.Exit(1)
	}
	input := os.NewFile(uintptr(descriptor), "stdin")
	code := run(os.Args[1:], input, os.Stdout, os.Stderr)
	input.Close()
	syscall.Syscall(syscall.SYS_FCNTL, os.Stdin.Fd(), syscall.F_SETFL, originalFlags)
	os.Exit(code)
}
