#!/bin/zsh
# Builds OneVoice Beta.app (2.3.0-beta) into a fresh temp directory; never touches the installed stable OneVoice.app.
set -eu
cd "${0:A:h}"
app="$(mktemp -d)/OneVoice Beta.app"
mkdir -p "$app/Contents/MacOS" "$app/Contents/Resources"
cp -X Info.plist "$app/Contents/"
cp -X resources/{bridge,spark_api,repair_v8,guard2}.py resources/prompt_repair_p4.txt "$app/Contents/Resources/"
xcrun swiftc -parse-as-library -O *.swift -o "$app/Contents/MacOS/OneVoiceBeta"
codesign --force --sign - "$app"
codesign --verify --strict --deep "$app"
print -r -- "$app"
