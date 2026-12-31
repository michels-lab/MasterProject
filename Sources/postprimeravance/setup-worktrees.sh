#!/usr/bin/env bash
set -euo pipefail
repo="$(git rev-parse --show-toplevel)"
primary="$(git -C "$repo" worktree list --porcelain | sed -n '1s/^worktree //p')"
[[ -n "$primary" && -d "$primary" ]] || { echo 'Primary worktree not available' >&2; exit 1; }
primary="$(cd "$primary" && pwd -P)"
# Reject temporary export/audit clones by default. Nonstandard names require explicit opt-in.
if [[ "${primary##*/}" != MasterProject && "${1:-}" != --allow-nonstandard-primary ]]; then
  echo "Refusing noncanonical primary worktree: $primary. Run from the intended MasterProject clone." >&2
  exit 1
fi
root="$(dirname "$primary")/postprimeravance"
[[ ! -L "$root" ]] || { echo "Symlink root refused: $root" >&2; exit 1; }
cd "$primary"
git fetch --no-tags origin 'refs/heads/postprimeravance/*:refs/remotes/origin/postprimeravance/*'
names=(caso-a-blockmesh caso-b-gmsh caso-c-contraccion caso-d-recalentamiento)
# Preflight all destinations before creating any worktree.
for name in "${names[@]}"; do
  branch="Sources/postprimeravance/$name"; dest="$root/$name"
  git show-ref --verify --quiet "refs/remotes/origin/$branch" || { echo "Missing remote branch: $branch" >&2; exit 1; }
  [[ ! -L "$dest" ]] || { echo "Symlink refused: $dest" >&2; exit 1; }
  if [[ -e "$dest" ]]; then
    [[ "$(git -C "$dest" rev-parse --show-toplevel 2>/dev/null || true)" == "$dest" && "$(git -C "$dest" branch --show-current 2>/dev/null || true)" == "$branch" && "$(git -C "$dest" rev-parse --path-format=absolute --git-common-dir 2>/dev/null || true)" == "$(git rev-parse --path-format=absolute --git-common-dir)" ]] || { echo "Destination occupied: $dest" >&2; exit 1; }
  elif git worktree list --porcelain | grep -Fxq "branch refs/heads/$branch"; then
    echo "Branch already checked out elsewhere: $branch" >&2; exit 1
  fi
done
mkdir -p "$root"
for name in "${names[@]}"; do
  branch="Sources/postprimeravance/$name"; dest="$root/$name"
  if [[ -e "$dest" ]]; then
    echo "Existing worktree preserved: $dest"
  elif git show-ref --verify --quiet "refs/heads/$branch"; then
    git worktree add "$dest" "$branch"
  else
    git worktree add --track -b "$branch" "$dest" "origin/$branch"
  fi
  printf 'Local vs remote (ahead/behind) %s: ' "$branch"
  git -C "$dest" rev-list --left-right --count "HEAD...origin/$branch"
done
git worktree list
