#!/bin/sh
# Runs every test in this folder; `make check` calls it.

cd "$(dirname "$0")" || exit 1
CALCURSE="$PWD/../calcurse" DATA_DIR="$PWD/data/" TEST_INIT="$PWD/test-init.sh"
export CALCURSE DATA_DIR TEST_INIT

passed=0 failed=0
for t in *-[0-9][0-9][0-9].sh; do
  if sh "./$t" >/dev/null 2>&1; then
    passed=$((passed + 1))
  else
    failed=$((failed + 1))
    echo "FAIL $t"
  fi
done
echo "$passed passed, $failed failed"
[ "$failed" -eq 0 ]
