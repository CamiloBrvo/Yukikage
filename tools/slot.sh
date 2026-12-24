#!/bin/bash
# Runs a heavy command (Blender, Chrome) when a machine slot is free: tools/slot.sh <command...>
# TWO slots at most, for everybody, and only while enough memory is free: with six games open at once the Mac ran out of memory and crashed (24 Dec, 14:53). Do not raise this.
# Slots are folders holding the owner's pid; a slot whose owner has died is taken over.
D=/tmp/yukikage-slots; mkdir -p "$D"; N=2; W=0; MIN=${MINFREE:-35}; [ "$MIN" -lt 25 ] && MIN=25
free() { memory_pressure 2>/dev/null | awk '/free percentage/ { gsub("%", "", $NF); print $NF }'; }
while :; do
  F=$(free); if [ "${F:-100}" -ge "$MIN" ]; then for i in $(seq 1 $N); do S="$D/$i"
    if mkdir "$S" 2>/dev/null; then echo $$ > "$S/pid"; trap 'rm -f "$S/pid"; rmdir "$S" 2>/dev/null' EXIT; trap 'exit 130' INT TERM; "$@"; exit $?; fi
    P=$(cat "$S/pid" 2>/dev/null); if [ -n "$P" ] && ! kill -0 "$P" 2>/dev/null; then rm -f "$S/pid"; rmdir "$S" 2>/dev/null; fi; done; fi
  sleep 2; W=$((W+2)); [ $((W % 30)) = 0 ] && echo "[slot] waiting ${W}s (memory free ${F}%)" >&2; done
