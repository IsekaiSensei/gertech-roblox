#!/usr/bin/env bash
# Builds engine-free copies of shared modules and runs tests/pure.spec.luau with the luau CLI.
set -euo pipefail
cd "$(dirname "$0")"
rm -rf build && mkdir -p build
cat > build/_shim.luau <<'S'
-- Minimal Roblox shims for offline tests
local Color3 = {}
function Color3.fromRGB(r, g, b) return { r = r, g = g, b = b } end
function Color3.fromHex(h) return { hex = h } end
function Color3.new(r, g, b) return { r = r, g = g, b = b } end
return Color3
S
for m in Config DecorGeometry ImageAssets ForgeRules ForgeFeed TetrominoGrid ForgeSession RecipeDefs ProgressionDefs ItemDefs; do
  { echo 'local Color3 = require("./_shim")'; sed -E 's#require\(script\.Parent\.([A-Za-z]+)\)#require("./\1")#' "../src/shared/$m.luau"; } > "build/$m.luau"
done
luau pure.spec.luau
# Artwork is optional; empty ImageAssets IDs use procedural visuals.
# A historical 24-file encoded bundle is quarantined under _OWNER_DELETE_REVIEW
# pending owner deletion. It remains tracked/public and is not used by these tests.
# Pure tests validate empty slots and URI parsing.
if [ -d ../assets/refs ] || [ -d ../assets/sheets ] || [ -d ../assets/sky ]; then
  echo "local visual files detected (ignored by Git); no repository asset requirement"
else
  echo "visual files: skipped (owner-held artwork is not stored in Git)"
fi
echo "image slots: defaults and asset-ID parsing covered by pure.spec.luau"
exit 0
