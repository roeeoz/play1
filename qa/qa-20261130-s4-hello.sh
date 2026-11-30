set -euo pipefail
# QA-20261130-S4
# QA30S4-2: prints "hello s4", then the epic's end marker as the last line. Takes no arguments; run with: bash qa/qa-20261130-s4-hello.sh
# reviewed
printf 'hello s4\n'
printf '%s\n' '-- qa-s4 --'
