# tests/command_test.py - Check the built command with a real open stdin pipe.

import pathlib
import subprocess
import tempfile


# Build outside the checkout and hold input open across the deadline
with tempfile.TemporaryDirectory() as directory:
    lab = pathlib.Path(__file__).resolve().parents[1]
    binary = str(pathlib.Path(directory) / "quiz")
    subprocess.run(["go", "build", "-o", binary, "./src"], cwd=lab, check=True)
    process = subprocess.Popen([binary, "-limit", "0.1"], cwd=lab,
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    try:
        process.stdin.write("\nencoding/csv\n")
        process.stdin.flush()
        process.wait(timeout=2)
        assert process.returncode == 0
        assert process.stdout.read().endswith("Correct: 1/3\n")
    finally:
        if process.poll() is None:
            process.kill()
            process.wait()
        process.stdin.close()
        process.stdout.close()

    # Fully buffered input must retain all answer lines after the start prompt
    result = subprocess.run([binary], cwd=lab, input="\nencoding/csv\nstdout\n1\n",
                            text=True, capture_output=True, check=True)
    assert result.stdout.endswith("Correct: 3/3\n")
    print("Built command timeout and scoring passed")
