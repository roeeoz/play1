# The greeting

## What the script prints and how to run it

The script `hello-world/hello.sh` is the smallest program in this repository. It has two lines: a shebang, `#!/bin/bash`, which tells the operating system to run the file with Bash, and one `echo` command. When it runs, it writes exactly one line to standard output:

```
Shalom, World!
```

The line ends with a single newline, added by `echo`. Nothing else is printed: there is no leading or trailing space, no second line, and nothing on standard error. The script takes no arguments and reads no input, environment variables or files, so it prints the same text every time, on every machine, and exits with status 0.

You can run it in two ways from the root of the repository. The first works everywhere Bash is installed, whatever the file's permissions:

```bash
bash hello-world/hello.sh
```

The second runs the file directly. It relies on the file's executable bit, which is set in git (mode `100755`), and on the shebang line:

```bash
./hello-world/hello.sh
```

Both print `Shalom, World!`. If the direct form fails with "Permission denied", the executable bit was lost, for example by copying the file through a tool that does not keep file modes; `chmod +x hello-world/hello.sh` restores it, and `git diff` will show the mode change if one happened.

To capture the greeting in another script, use command substitution: `greeting="$(bash hello-world/hello.sh)"`. The substitution strips the trailing newline, so `$greeting` holds exactly `Shalom, World!`. To compare the output byte for byte, including the newline, pipe it to `od -c` or `xxd`.

The behaviour is pinned by tests. `tests/test_hello_sh.py` runs the script with Python's `subprocess` and checks that it exits with 0, that standard output is exactly `Shalom, World!` followed by one newline, and that standard error is empty. The same file checks the structure of the script: the first line must be `#!/bin/bash`, the file must be executable by its owner, and the folder `hello-world/` must hold nothing but `hello.sh`. Run these tests with:

```bash
pip install -e ".[test]"
python -m pytest tests/test_hello_sh.py
```

Because the folder may hold only the script, notes and helpers about it live elsewhere, such as this page in `docs/`.

There is one more consumer of the text that is not part of the test suite. The display team keeps a contract check in `checks/greeting_contract.sh`, which runs the script and compares its output with the text their signage boards expect. That folder is theirs: this repository does not edit it. When the greeting changes, their check reports a mismatch until they update their contract, as described in the last section of this page.

In short: one command, one line, always the same, `Shalom, World!`.
