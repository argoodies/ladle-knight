#!/bin/sh
# set the app's version everywhere at once: android versionName, iOS MARKETING_VERSION and the developer menu's APPVER (web copy)
# usage: tools/ver.sh 0.2.3
set -e
cd "$(dirname "$0")/.."
V="$1"; [ -n "$V" ] || { echo "usage: tools/ver.sh <version>"; exit 1; }
sed -i "s/versionName '[^']*'/versionName '$V'/" android/app/build.gradle
sed -i "s/MARKETING_VERSION: \"[^\"]*\"/MARKETING_VERSION: \"$V\"/" ios/project.yml
sed -i "s/^const APPVER = '[^']*'/const APPVER = '$V'/" index.html
grep -n "versionName\|MARKETING_VERSION" android/app/build.gradle ios/project.yml; grep -n "^const APPVER" index.html | cut -c1-40
