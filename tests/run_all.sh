#!/bin/bash
# Every automatic check, side by side, in throwaway folders and sandboxes. Changes nothing on your system. About a minute.
#   tests/run_all.sh             add --desktop to also open real apps in hidden test desktops (pictures are kept, look at them)
cd "$(dirname "$(readlink -f "$0")")/.." || exit 1
O=$(mktemp -d); bad=0
go() { local n=$1; shift; ( "$@" >"$O/$n" 2>&1; echo $? >"$O/$n.code" ) & }
go cli python3 tests/test_cli.py; go system python3 tests/test_system.py; go files python3 tests/test_files.py
wait
if [ "${1:-}" = --desktop ]; then
  export ARC_TMP=$O; d=90
  for t in a-gtk3 c-shell f-live g-picker h-applied i-login k-pointer l-self-loading; do d=$((d + 1)); ARC_DISP=:$d go "desk-$t" bash tests/desk.sh Arclight 1920x1080 "tests/$t.sh"; sleep 1; done
  wait
  for f in "$O"/desk-*.code; do n=${f%.code}; grep -q 'alive at end: yes' "$n" && ! grep -qE 'never appeared|RESTARTED|WRONG' "$n" || echo 1 >"$f"; done
fi
for f in "$O"/*.code; do n=${f%.code}; if [ "$(cat "$f")" = 0 ]; then echo "PASS  $(basename "$n"): $(grep -E '[0-9]+ tests' "$n" | tail -1)"; else bad=1; echo "FAIL  $(basename "$n")"; grep -A3 -E 'FAIL|Error|never appeared|WRONG' "$n" | head -20; fi; done
echo "Details: $O"; exit $bad
