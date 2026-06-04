#!/usr/bin/env bash
set -euo pipefail

VT_FILE="${1:-}"
LSPCI_FILE="${2:-}"
LIMIT="${3:-256}"

if [[ -z "$VT_FILE" || -z "$LSPCI_FILE" ]]; then
  echo "Usage: $0 <lspci_vt.txt|.log> <lspci.txt|.log> [bus_limit(default 256)]"
  exit 1
fi
if [[ ! -f "$VT_FILE" || ! -f "$LSPCI_FILE" ]]; then
  echo "ERROR: input files not found"
  exit 1
fi

# Helpers
hex2dec() { printf "%d" $((16#$1)); }

# Read ranges
ranges=()
while read -r line; do
  if [[ "$line" =~ \[([0-9a-fA-F]+)-([0-9a-fA-F]+)\] ]]; then
    s=${BASH_REMATCH[1],,}
    e=${BASH_REMATCH[2],,}
    ranges+=("$s-$e|$line")
  fi
done < "$VT_FILE"

if [[ ${#ranges[@]} -eq 0 ]]; then
  echo "No bus ranges found in $VT_FILE"
  exit 1
fi

# Parse lspci buses
# Supports both: 0000:3b:00.0 and 3b:00.0
bus_list=()
while read -r line; do
  tok=$(awk '{print $1}' <<< "$line")
  [[ -z "$tok" ]] && continue
  IFS=':' read -r a b c <<< "$tok"
  if [[ -n "$c" ]]; then
    bus="$b"
  else
    bus="$a"
  fi
  bus=${bus%%.*}
  if [[ "$bus" =~ ^[0-9a-fA-F]{2}$ ]]; then
    bus_list+=("${bus,,}")
  fi
done < "$LSPCI_FILE"

# Build bus->device count
declare -A BUS_DEVCOUNT
for b in "${bus_list[@]}"; do
  ((BUS_DEVCOUNT[$b]++))
done

# Range summary
printf "========== PCIe Topology Analyzer (OFFLINE) ==========\n"

# Compute union coverage
# Build list of [start,end] ints
range_ints=()
for r in "${ranges[@]}"; do
  key=${r%%|*}
  s=${key%-*}
  e=${key#*-}
  range_ints+=("$(hex2dec "$s") $(hex2dec "$e")")
done

# Sort ranges by start
IFS=$'\n' sorted=($(printf "%s\n" "${range_ints[@]}" | sort -n -k1,1 -k2,2))

# Merge for union
union_count=0
union_start=-1
union_end=-1
for item in "${sorted[@]}"; do
  s=${item%% *}
  e=${item##* }
  if (( union_start == -1 )); then
    union_start=$s; union_end=$e; continue
  fi
  if (( s <= union_end + 1 )); then
    (( e > union_end )) && union_end=$e
  else
    union_count=$((union_count + (union_end - union_start + 1)))
    union_start=$s; union_end=$e
  fi
done
union_count=$((union_count + (union_end - union_start + 1)))

# Max bus seen
max_range_end=$(printf "%s\n" "${range_ints[@]}" | awk '{print $2}' | sort -n | tail -1)
max_device_bus=-1
for b in "${!BUS_DEVCOUNT[@]}"; do
  dec=$((16#$b))
  (( dec > max_device_bus )) && max_device_bus=$dec
done

# Header
printf "\n\nInputs:\n- VT file: %s\n- LSPCI file: %s\n" "$VT_FILE" "$LSPCI_FILE"
printf "Bus limits:\n- Spec limit (0x00-0xFF): %s buses\n- Max bus in VT ranges: 0x%02x (%d)\n- Max bus in devices: 0x%02x (%d)\n" \
  "$LIMIT" "$max_range_end" "$max_range_end" "$max_device_bus" "$max_device_bus"

if (( max_range_end >= LIMIT )); then
  echo "WARN: Bus number range exceeds limit"
else
  echo "OK: Bus number range within limit"
fi

# Per-range utilization using occupied buses (unique bus numbers)
printf "\n===== Range Utilization (by occupied buses) =====\n"

# Prepare bus occupancy set
# BUS_DEVCOUNT already has buses seen

# Map for per-range occupied count and device count
for r in "${ranges[@]}"; do
  key=${r%%|*}
  s=${key%-*}
  e=${key#*-}
  sdec=$((16#$s)); edec=$((16#$e))
  used=$((edec - sdec + 1))
  occ=0
  devs=0
  for b in "${!BUS_DEVCOUNT[@]}"; do
    bdec=$((16#$b))
    if (( bdec >= sdec && bdec <= edec )); then
      ((occ++))
      devs=$((devs + BUS_DEVCOUNT[$b]))
    fi
  done
  waste=$((used - occ))
  printf "Range %s | Bus=%3d | OccBus=%3d | Dev=%3d | WasteBus=%3d\n" "$key" "$used" "$occ" "$devs" "$waste"

done

# Union usage
printf "\n===== Summary =====\n"
printf "Union Bus Used     : %d\n" "$union_count"
printf "Usage Ratio        : %d%%\n" $((union_count * 100 / LIMIT))

if (( union_count > LIMIT )); then
  echo "FAIL: BUS EXHAUSTION RISK (bus numbers)"
else
  echo "OK: Bus numbers not exhausted"
fi

cat <<'NOTE'
\nNotes:
- This only checks bus-number exhaustion. BAR allocation failures usually mean MMIO/IO space exhaustion or firmware window limits, not bus-number overflow.
NOTE

