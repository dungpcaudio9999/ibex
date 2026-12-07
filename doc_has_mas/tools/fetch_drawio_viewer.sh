#!/bin/sh
# Fetch the official draw.io viewer engine (Apache-2.0) used to render .drawio -> PNG offline.
set -e
D=$(mktemp -d)
git clone -q --depth 1 --filter=blob:none --sparse https://github.com/jgraph/drawio.git "$D/d"
git -C "$D/d" sparse-checkout set --no-cone /src/main/webapp/js/viewer-static.min.js
mkdir -p "$(dirname "$0")/vendor"
cp "$D/d/src/main/webapp/js/viewer-static.min.js" "$(dirname "$0")/vendor/"
