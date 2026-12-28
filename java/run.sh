#!/bin/sh
set -eu
cd "$(dirname "$0")"
out=$(mktemp -d)
trap 'rm -f "$out"/*.class; rmdir "$out"' EXIT
javac --release 17 -encoding UTF-8 -d "$out" ./*.java
java -ea -cp "$out" Demo "$@"
