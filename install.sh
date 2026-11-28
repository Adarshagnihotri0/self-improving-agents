#!/usr/bin/env bash
# Install the governance kit into another repository.
#
#   ./install.sh /path/to/your-repo           # copy files that don't exist yet
#   ./install.sh /path/to/your-repo --force   # also overwrite existing ones
#
# Copies .github/governance/, .github/agents/, .github/prompts/, .ai/ and a
# .github/copilot-instructions.md template. Existing files are kept unless --force.

set -euo pipefail

usage() { echo "usage: $0 <target-repo> [--force]" >&2; exit 2; }

[[ $# -ge 1 ]] || usage
target=$1
force=${2:-}
[[ -z "$force" || "$force" == "--force" ]] || usage
[[ -d "$target" ]] || { echo "error: $target is not a directory" >&2; exit 1; }

kit="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
copied=0
kept=0

copy_file() {
  local rel=$1
  local dest="$target/$rel"
  if [[ -e "$dest" && "$force" != "--force" ]]; then
    kept=$((kept + 1))
    return
  fi
  mkdir -p "$(dirname "$dest")"
  cp "$kit/$rel" "$dest"
  copied=$((copied + 1))
}

while IFS= read -r -d '' file; do
  copy_file "${file#"$kit"/}"
done < <(find "$kit/.github/governance" "$kit/.github/agents" "$kit/.github/prompts" "$kit/.ai" -type f -print0)
copy_file ".github/copilot-instructions.md"

echo "governance kit: $copied file(s) copied, $kept existing file(s) kept${force:+ (overwritten)} in $target"
echo "next: fill in the 'Project context' section of $target/.github/copilot-instructions.md"
