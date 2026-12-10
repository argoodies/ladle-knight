#!/bin/sh
# set the app's version: android versionName and iOS MARKETING_VERSION, the only two places it is written. The builds copy it into
# the game for the developer menu, and build numbers count up by themselves (iOS 1000 + run number, Android the run number)
# usage: tools/ver.sh 0.2.3
set -e
cd "$(dirname "$0")/.."
V="$1"; [ -n "$V" ] || { echo "usage: tools/ver.sh <version>"; exit 1; }
sed -i "s/versionName '[^']*'/versionName '$V'/" android/app/build.gradle
sed -i "s/MARKETING_VERSION: \"[^\"]*\"/MARKETING_VERSION: \"$V\"/" ios/project.yml
grep -n "versionName\|MARKETING_VERSION" android/app/build.gradle ios/project.yml
