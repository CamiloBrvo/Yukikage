#!/bin/bash
# Runs a heavy command (Blender, Chrome) when a machine slot is free: tools/slot.sh <command...>
# TWO slots at most, for everybody, and only while enough memory is free: with six games open at once the Mac ran out of memory and crashed (24 Dec, 14:53). Do not raise this.
# First come, first served: each waiting job holds a numbered ticket. Slots and tickets hold their owner's pid; those of dead owners are taken away.
D=/tmp/yukikage-slots; Q=/tmp/yukikage-queue; mkdir -p "$D" "$Q"; N=2; W=0; MIN=${MINFREE:-35}; [ "$MIN" -lt 25 ] && MIN=25
free() { memory_pressure 2>/dev/null | awk '/free percentage/ { gsub("%", "", $NF); print $NF }'; }
K="$Q/$(printf '%s-%06d' "$(date +%s)" $$)"; S=""; echo $$ > "$K"
bye() { [ -f "$K" ] && rm -f "$K"; [ -n "$S" ] && { rm -f "$S/pid"; rmdir "$S" 2>/dev/null; }; }
trap bye EXIT; trap 'exit 130' INT TERM
while :; do
  for t in "$Q"/*; do P=$(cat "$t" 2>/dev/null); [ -n "$P" ] && ! kill -0 "$P" 2>/dev/null && rm -f "$t"; done
  for i in $(seq 1 $N); do P=$(cat "$D/$i/pid" 2>/dev/null); if [ -n "$P" ] && ! kill -0 "$P" 2>/dev/null; then rm -f "$D/$i/pid"; rmdir "$D/$i" 2>/dev/null; fi; done
  F=$(free); if [ "$(ls "$Q" | head -1)" = "$(basename "$K")" ] && [ "${F:-100}" -ge "$MIN" ]; then
    for i in $(seq 1 $N); do if mkdir "$D/$i" 2>/dev/null; then S="$D/$i"; echo $$ > "$S/pid"; rm -f "$K"; "$@"; exit $?; fi; done; fi
  sleep 1; W=$((W+1)); [ $((W % 30)) = 0 ] && echo "[slot] waiting ${W}s (memory free ${F}%, $(ls "$Q" | wc -l | tr -d ' ') in the queue)" >&2; done
