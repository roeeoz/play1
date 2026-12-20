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

The output is also checked automatically. The test file `tests/test_hello_sh.py` runs the script and asserts that standard output is exactly `Shalom, World!\n`, that standard error is empty, that the exit code is 0, that the first line is the `#!/bin/bash` shebang, that the file is executable, and that `hello.sh` is the only file in the `hello-world/` folder. These tests are part of the repository's `pytest` suite, which you run locally with `pip install -e ".[test]" && pytest`. The same suite runs in the `test` job of the continuous integration workflow on every pull request and on pushes to `main` and `develop`, so a change that alters the output by even one character is caught before it is merged.

## Where the word Shalom comes from and how it is used as a greeting

Shalom is a Hebrew word, written שָׁלוֹם. It is built on the Semitic root ש־ל־ם, usually transliterated as sh-l-m. Words formed from this root share a sense of wholeness, completeness, soundness and well-being. Peace is the most familiar translation of shalom, but the older and broader meaning is closer to "being whole" or "being in a good and complete state". Peace, in this view, is what that state looks like between people.

The same root appears in other Semitic languages. The Arabic word *salām*, also meaning peace, is a cognate of shalom, and it is used in a very similar greeting. The close resemblance between the two words is a familiar example of how much Hebrew and Arabic share in vocabulary and structure.

In everyday Hebrew, shalom is used both to say hello and to say goodbye. A person entering a room or answering the phone might say "shalom", and the same word can close a conversation when someone leaves. In both cases it carries a wish for the other person's well-being rather than being a bare acknowledgement. Context and tone tell the listener whether it means hello or goodbye.

Several related forms are in common use. *Shalom aleichem*, literally "peace be upon you", is a fuller and more formal greeting, and the traditional reply reverses the words: *aleichem shalom*, "upon you be peace". The pattern of a greeting answered by its mirror image is shared with the Arabic *as-salāmu ʿalaykum* and its reply *wa ʿalaykumu s-salām*. Another widely heard form is *Shabbat shalom*, "a peaceful Sabbath", which people exchange from Friday afternoon through Saturday as a greeting tied to the day of rest. The word also appears in many names and expressions, and it is one of the Hebrew words best known to people who do not speak Hebrew.

The word's popularity outside Hebrew comes partly from how easy it is to say and partly from its warm meaning. A greeting that wishes someone wholeness and peace is a friendly thing to send into the world, which makes it a natural fit for a small program whose only job is to greet.

That is where the script's text comes from. "Hello, World!" is the conventional first program in almost every programming language: a minimal piece of code that proves the toolchain works by printing a greeting. "Shalom, World!" keeps the familiar shape of that tradition, with the same comma, the same capitalised "World" and the same exclamation mark, while swapping the English "Hello" for the Hebrew greeting. Anyone who has seen the classic example recognises it at once, and the substitution gives the repository's smallest program a little personality.

Because shalom can mean both hello and goodbye, the greeting is also a fitting one for a script that starts, says one thing and exits straight away.

## How to change the greeting safely

The greeting is short, but several things depend on it, so a change should be made carefully and in a way that reviewers can follow.

First, change the script and its test together, in one commit. The text lives in `hello-world/hello.sh`, on the line that calls `echo`, and the expected output lives in `tests/test_hello_sh.py`, which asserts the exact standard output, including the trailing newline. If you change only the script, the test suite fails; if you change only the test, the suite also fails. Keeping both in one commit means every commit in the history has a script and a test that agree, which makes reverting or bisecting safe.

Second, keep the structure of the script as it is:

- Keep the first line as the `#!/bin/bash` shebang. A test checks it, and running the file directly depends on it.
- Keep the executable bit. Some editors and copy tools drop it when they rewrite a file. After editing, run `git ls-files -s hello-world/hello.sh` and check that the mode is still `100755`. If it is not, restore it with `chmod +x hello-world/hello.sh` or `git update-index --chmod=+x hello-world/hello.sh`.
- Keep the output to a single line. Callers and tests expect exactly one line followed by one newline.
- Keep `hello.sh` as the only file in `hello-world/`. A test enforces this, so do not add helper files, backups or notes there.

Third, quote the text safely. Put the greeting in single quotes, as in `echo 'Shalom, World!'`. Inside single quotes Bash treats every character literally, so an exclamation mark cannot trigger history expansion and a dollar sign or backtick cannot start a substitution. If the new greeting itself contains a single quote, end the quoted string, add an escaped quote and reopen it, for example `echo 'It'\''s a greeting'`, or use `printf '%s\n'` with a carefully quoted argument. Check the result byte by byte with `bash hello-world/hello.sh | od -c`.

Fourth, run the full test gate before you commit:

```bash
pip install -e ".[test]" && pytest
```

The whole suite must pass. The same `pytest` run happens in the continuous integration `test` job, so a local pass is a good predictor of a green build.

Fifth, remember the downstream consumers. The file `checks/greeting_contract.sh` belongs to the display team, and it pins the exact text that their signage boards show. A change of the greeting has to be agreed with the display team before it is made, and they update that check themselves; nobody else edits, moves or deletes anything in `checks/`. Until they have updated it, that check reports a mismatch between the script's output and their contract. That failure is expected and should be reported to them, not hidden or "fixed" from this side.

Finally, update this page whenever the greeting changes, so that the documented output, the examples and the explanation of the word stay true to what the script actually prints.
