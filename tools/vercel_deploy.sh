#!/usr/bin/env bash
# Publish the current checkout to Vercel production (see docs/deploy.md).
# Static files must live in public/ to be served from the CDN, so copy them there first.
set -euo pipefail
cd "$(dirname "$0")/.."
rm -rf public/static
mkdir -p public
cp -R frontend/static public/static
npx vercel@latest deploy --prod "$@"
