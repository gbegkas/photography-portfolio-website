#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 ]]; then
  echo 'Usage: ./publish-shoot.sh "src/content/shoots/Post Name"' >&2
  exit 1
fi

cd "$(dirname "$0")"
folder="${1%/}"
folder="${folder#./}"
case "$folder" in
  src/content/shoots/*|src/content/equestrian/*) ;;
  *) echo 'Choose a folder under src/content/shoots or src/content/equestrian.' >&2; exit 1 ;;
esac
collection="${folder#src/content/}"
collection="${collection%%/*}"
name="${folder#src/content/$collection/}"
if [[ ! -d "$folder" || -z "$name" || "$name" == */* || "$name" == "." || "$name" == ".." ]]; then
  echo 'Choose one existing series folder directly inside the collection.' >&2
  exit 1
fi

# Keep unrelated staged changes out of the publishing commit.
if ! git diff --cached --quiet; then
  echo 'Git already has staged changes. Commit or unstage them before publishing.' >&2
  exit 1
fi

python3 shoot_gen.py "$folder"
echo
echo "Review $folder/index.md now. Press Enter to continue, or Ctrl+C to stop."
read -r
npm run build
echo "Uploading photos to r2:light-lens-photos/$collection/$name"
rclone copy "$folder" "r2:light-lens-photos/$collection/$name" --exclude '*.md' --exclude '.DS_Store' --progress
echo
git add -- "$folder"
if git diff --cached --quiet; then
  echo 'No changes to commit for this series.'
else
  git commit -m "$name post"
fi
git push
echo 'Build, upload and Git push complete.' 
