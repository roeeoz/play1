# The greeting: Shalom, World!

## What the script prints and how to run it

The script `hello-world/hello.sh` prints a single line of text and nothing else. The exact output is `Shalom, World!` followed by one trailing newline character. There are no leading spaces, no trailing spaces, no blank lines before or after it, and no colour codes or other control characters. Nothing at all is written to standard error, and the script always exits with status code 0, which tells the shell and any calling program that it finished successfully.

The script is deliberately tiny. It has exactly two lines. The first line is the shebang, `#!/bin/bash`, which tells the operating system to run the file with the Bash shell when it is executed directly. The second line is `echo 'Shalom, World!'`, which writes the greeting to standard output. The text is wrapped in single quotes so that the exclamation mark is always treated as a plain character. In some interactive Bash sessions an unquoted or double-quoted `!` triggers history expansion, and single quotes rule that out under every shell setting.

There are two common ways to run the script. The first is to hand it to Bash explicitly:

```bash
bash hello-world/hello.sh
```

This works whether or not the file has its executable bit, because Bash reads the file as input rather than asking the operating system to execute it. The second way is to run the file directly:

```bash
./hello-world/hello.sh
```

This works because the file is stored in the repository with mode `100755`, which means it is executable, and because its shebang names the interpreter. When you run it this way the operating system reads the shebang and starts `/bin/bash` with the script as its argument. If you ever see a "Permission denied" error, the executable bit has been lost, usually by a copy or an editor that rewrote the file; `git ls-files -s hello-world/hello.sh` shows the mode that Git has recorded.

The script does not depend on the current working directory. It reads no files, writes no files, takes no arguments and uses no environment variables, so you can call it by its path from anywhere, for example `bash /path/to/repo/hello-world/hello.sh` from your home directory, and the result is the same. Any arguments you pass are simply ignored.

You can confirm the exact bytes it prints with `od -c`:

```bash
bash hello-world/hello.sh | od -c
```

The output shows the fourteen characters of `Shalom, World!` followed by `\n`, and nothing more.

The output is also checked automatically. The test file `tests/test_hello_sh.py` runs the script and asserts that standard output is exactly `Shalom, World!\n`, that standard error is empty, that the exit code is 0, that the first line is the `#!/bin/bash` shebang, that the file is executable, and that `hello.sh` is the only file in the `hello-world/` folder. These tests are part of the repository's `pytest` suite, which you run locally with `pip install -e ".[test]" && pytest`. The same suite runs in the `test` job of the continuous integration workflow on every push and pull request, so a change that alters the output by even one character is caught before it is merged.
