#!/usr/bin/env bash
# Create base/<name> + pr/<name> branch pairs for every --no-ff merge on develop, so each change can be
# opened as a real GitHub pull request (pr/<name> -> base/<name>) and genuinely peer-reviewed.
# DRY_RUN=1 (default) only prints. Run `DRY_RUN=0 scripts/replay_as_prs.sh` to push.
set -eu
DRY_RUN="${DRY_RUN:-1}"
git log develop --merges --first-parent --format='%H %P %s' | while read -r merge p1 p2 subject; do
  name="$(echo "$subject" | sed -E "s/^Merge branch '([^']+)'.*/\1/" | tr '/' '-')"
  echo "PR: pr/$name -> base/$name   (base=$p1  tip=$p2)"
  if [ "$DRY_RUN" = "0" ]; then
    git branch -f "base/$name" "$p1"; git branch -f "pr/$name" "$p2"
    git push -f origin "base/$name" "pr/$name"
  fi
done
