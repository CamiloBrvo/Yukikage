#!/bin/bash
# Runs a heavy command (Blender, Chrome) when one of N machine slots is free: tools/slot.sh <command...>
# Slots are folders holding the owner's pid; a slot whose owner has died is taken over.
D=/tmp/yukikage-slots; mkdir -p "$D"; N=${SLOTS:-3}; W=0
while :; do for i in $(seq 1 $N); do S="$D/$i"; if mkdir "$S" 2>/dev/null; then echo $$ > "$S/pid"; trap 'rm -f "$S/pid"; rmdir "$S" 2>/dev/null' EXIT; trap 'exit 130' INT TERM; "$@"; exit $?; fi
  P=$(cat "$S/pid" 2>/dev/null); if [ -n "$P" ] && ! kill -0 "$P" 2>/dev/null; then rm -f "$S/pid"; rmdir "$S" 2>/dev/null; fi; done
  sleep 1; W=$((W+1)); [ $((W % 30)) = 0 ] && echo "[slot] waiting ${W}s" >&2; done
