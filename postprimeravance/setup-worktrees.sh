#!/usr/bin/env bash
set -euo pipefail
repo="$(git rev-parse --show-toplevel)"
cd "$repo"
git fetch origin
root="$(dirname "$repo")/postprimeravance"
mkdir -p "$root"
for name in caso-a-blockmesh caso-b-gmsh caso-c-contraccion caso-d-recalentamiento; do
  branch="postprimeravance/$name"
  dest="$root/$name"
  git show-ref --verify --quiet "refs/remotes/origin/$branch" || { echo "Missing remote branch: $branch"; exit 1; }
  if [[ -e "$dest" || -L "$dest" ]]; then
    if [[ "$(git -C "$dest" rev-parse --show-toplevel 2>/dev/null || true)" == "$dest" && "$(git -C "$dest" branch --show-current)" == "$branch" ]]; then
      echo "Existing worktree preserved: $dest"
      continue
    fi
    echo "Destination occupied: $dest"; exit 1
  fi
  if git show-ref --verify --quiet "refs/heads/$branch"; then
    git worktree add "$dest" "$branch"
  else
    git worktree add --track -b "$branch" "$dest" "origin/$branch"
  fi
done
git worktree list
