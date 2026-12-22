#!/usr/bin/env bash
# Create the next numbered Architecture Decision Record from the template, and add its row
# to the end of the index table in docs/adr/README.md.
# Usage: scripts/new-adr.sh "Store sources in a synced folder"
set -euo pipefail

if [ $# -ne 1 ] || [ -z "$1" ]; then
  echo "Usage: $0 \"Decision title\"" >&2
  exit 1
fi

title="$1"
# A line break would break the sed expression below and the one-line heading.
case "$title" in
  *$'\n'* | *$'\r'*)
    echo "The title must be a single line." >&2
    exit 1
    ;;
esac

adr_dir="$(cd "$(dirname "$0")/.." && pwd)/docs/adr"
template="$adr_dir/template.md"
index="$adr_dir/README.md"

last=$(find "$adr_dir" -maxdepth 2 -name '[0-9][0-9][0-9][0-9]-*.md' -exec basename {} \; \
  | sort | tail -n 1 | cut -c1-4)
next=$(printf '%04d' $((10#${last:-0} + 1)))

slug=$(printf '%s' "$title" | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9]+/-/g; s/^-+|-+$//g')
if [ -z "$slug" ]; then
  echo "The title needs at least one letter or digit." >&2
  exit 1
fi
target="$adr_dir/$next-$slug.md"

if [ -e "$target" ]; then
  echo "Refusing to overwrite $target" >&2
  exit 1
fi

today=$(date +%F)
# Escape characters sed treats specially in a replacement, so titles like "A/B" work.
sed_title=$(printf '%s' "$title" | sed 's/[\/&]/\\&/g')
# Write to temporary files first, so a failure never leaves an empty ADR that would take
# up the next number, or a row without its record.
tmp=$(mktemp "$adr_dir/.new-adr.XXXXXX")
tmp_index=$(mktemp "$adr_dir/.new-adr-index.XXXXXX")
trap 'rm -f "$tmp" "$tmp_index"' EXIT
# Give the new index the old one's permissions, so it can replace it by rename.
cp -p "$index" "$tmp_index"

# A bar would end the table cell, so the row escapes it; the heading keeps it.
row="| [$next]($next-$slug.md) | ${title//|/\\|} | Proposed | $today |"
# ENVIRON, not -v, because -v would turn the escaped bar back into a plain one.
if ! ROW="$row" awk '
  # Skip fenced code as the check does, so an example index is never the one written to: a
  # block closes only on a run of its own character, at least as long, with nothing after it.
  match($0, /^ ? ? ?(```+|~~~+)/) {
    run = substr($0, RSTART, RLENGTH); sub(/^ +/, "", run)
    if (fence == "") {
      fence = run
    } else if (substr(run, 1, 1) == substr(fence, 1, 1) && length(run) >= length(fence) && substr($0, RSTART + RLENGTH) ~ /^[ \t\r]*$/) {
      fence = ""
    }
  }
  fence == "" && /^## / { heading = $0; sub(/[ \t\r]+$/, "", heading); in_index = (heading == "## Index") }
  fence == "" && in_index && /^\|/ { in_table = 1; print; next }
  in_table && !done { print ENVIRON["ROW"]; done = 1 }
  { print }
  END {
    if (in_table && !done) { print ENVIRON["ROW"]; done = 1 }
    if (!done) exit 3
  }
' "$index" > "$tmp_index"; then
  echo "No index table under \"## Index\" in $index, so nothing was created. Restore the table, then try again." >&2
  exit 1
fi

sed -e "1s/.*/# $next. $sed_title/" \
    -e "s/^- Date: YYYY-MM-DD$/- Date: $today/" \
    "$template" > "$tmp"
mv "$tmp" "$target"
# A rename never leaves a half-written index, as copying over it could.
mv "$tmp_index" "$index"

echo "$target"
echo "Next: fill it in, and set its status in both the record and its row in docs/adr/README.md."
