#!/usr/bin/env bash
# Download a YouTube playlist as MP4 (best quality) and extract 320kbps MP3s.
# Files are saved as "<index> - <title>.<ext>" in two sibling folders.
#
# Usage:
#   ./download_yt_playlist.sh [OUTPUT_DIR] [PLAYLIST_URL]
#
# Defaults: OUTPUT_DIR=./yt_downloads, PLAYLIST_URL=the one hard-coded below.
#
# Requirements: yt-dlp, ffmpeg
#   macOS:  brew install yt-dlp ffmpeg
#   Linux:  pipx install yt-dlp  &&  apt/dnf install ffmpeg
#   Windows: winget install yt-dlp.yt-dlp ffmpeg
set -euo pipefail

PLAYLIST_URL="${2:-https://youtube.com/playlist?list=PLr2laGTB11mpW90AwWPRz7xECt_fxq8Gh}"
BASE_DIR="${1:-./yt_downloads}"
VIDEO_DIR="$BASE_DIR/mp4"
AUDIO_DIR="$BASE_DIR/mp3"

for cmd in yt-dlp ffmpeg; do
  command -v "$cmd" >/dev/null 2>&1 || { echo "Missing dependency: $cmd" >&2; exit 1; }
done

mkdir -p "$VIDEO_DIR" "$AUDIO_DIR"

NAME_TEMPLATE='%(playlist_index)02d - %(title)s.%(ext)s'

echo "==> Downloading videos to $VIDEO_DIR"
yt-dlp \
  --ignore-errors \
  --no-overwrites \
  --continue \
  --embed-metadata \
  --embed-thumbnail \
  -f 'bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/bv*+ba/b' \
  --merge-output-format mp4 \
  -o "$VIDEO_DIR/$NAME_TEMPLATE" \
  "$PLAYLIST_URL"

echo "==> Extracting 320kbps MP3s to $AUDIO_DIR"
shopt -s nullglob
for video in "$VIDEO_DIR"/*.mp4; do
  base=$(basename "$video" .mp4)
  out="$AUDIO_DIR/$base.mp3"
  if [[ -f "$out" ]]; then
    echo "  skip (exists): $base.mp3"
    continue
  fi
  ffmpeg -hide_banner -loglevel error -nostdin \
    -i "$video" -vn -codec:a libmp3lame -b:a 320k \
    -map_metadata 0 -id3v2_version 3 \
    "$out"
  echo "  done: $base.mp3"
done

echo
echo "All done."
echo "  Videos: $VIDEO_DIR"
echo "  Audio:  $AUDIO_DIR"
