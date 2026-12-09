#!/bin/bash
# Put an Android build from the "Android APK" workflow on https://ladle-knight.fly.dev/android (the support and download site, fly.site.toml; MELO 2026-12-09)
# usage: tools/publish_android.sh <run number> [--no-deploy]      (the release is android-<run>)
set -eo pipefail
RUN=$1; [ -n "$RUN" ] || { echo "usage: $0 <run> [--no-deploy]"; exit 1; }
cd "$(dirname "$0")/../deploy"
gh release download "android-$RUN" -R argoodies/stranger-ramen -p ladle-knight.apk -O ladle-knight.apk --clobber \
  || gh release download "android-$RUN" -R argoodies/stranger-ramen -p ramen-puzzle.apk -O ladle-knight.apk --clobber      # releases before 2026-12-07 carry the old name
VER=$(sed -n "s/.*versionName '\(.*\)'.*/\1/p" ../android/app/build.gradle)
SIZE=$(python3 -c "import os; n=os.path.getsize('ladle-knight.apk'); print(f'{n/1048576:.1f} MB' if n >= 1048576 else f'{round(n/1024)} KB')")
python3 - "$VER" "$RUN" "$SIZE" <<'PY'
import re, sys
ver, run, size = sys.argv[1:]
s = open('android.html').read()
s, n = re.subn(r'<small>v[^<]*· APK · [^<]*</small>', f'<small>v{ver} · APK · {size}</small>', s)      # one line for all three languages, as the page now writes it
assert n == 1, 'version line not found in android.html'
open('android.html', 'w').write(s)
PY
grep -o '<small>v[^<]*· APK[^<]*' android.html
[ "$2" = "--no-deploy" ] || TMPDIR=${TMPDIR:-/dev/shm} FLY_API_TOKEN=$(cat /root/.fly_token) ~/.fly/bin/flyctl deploy -c fly.site.toml --ha=false --remote-only
