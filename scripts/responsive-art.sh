#!/bin/bash
# Optional release step. Keep the originals for large screens, print and sharing.
set -eu -o pipefail
cd "$(dirname "$0")/../public/art"
mkdir -p small
encode_webp() {
  dwebp -quiet "$1.webp" -ppm -o - | cwebp -quiet -m 6 -q "$3" -resize "$2" 0 -o "small/$1.webp" -- -
}
encode_webp atlas 1188 80
for chapter in {1..16}; do
  encode_webp "$chapter" 576 77
done
