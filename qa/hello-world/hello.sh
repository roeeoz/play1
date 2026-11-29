#!/bin/bash
# Prints "hello world". Accepts only --help; any other argument exits 2.

if [ "$#" -eq 0 ]; then
    printf 'hello world\n'
    exit 0
fi

if [ "$#" -eq 1 ] && [ "$1" = "--help" ]; then
    printf 'Usage: hello.sh - prints "hello world" to standard output.\n'
    exit 0
fi

printf 'hello.sh: unknown argument (try --help)\n' >&2
exit 2
