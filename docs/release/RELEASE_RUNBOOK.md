# Release runbook: OneVoice 2.3.0-beta

**Run only after the user explicitly authorizes publishing.**

- **Deadline:** **2026-12-20 23:59 UTC** (Beijing 2026-12-21 07:59).
- **Public actions** are marked 🔓. Every other step changes nothing outside this Mac.
- **Paths** are relative to the project root `#9/`.
- **Single source of release values:** `Submission23/release/release_values.json`. The owner, repo and tag below are read from it; nothing is typed by hand.

## 0. Gate (all must be true before any 🔓 step)
- [ ] The user has explicitly authorized publishing.
- [ ] The user has explicitly approved the licence and the copyright holder name. `LICENSE` is only an MIT **draft** until then.
- [ ] The user has supplied their display name, profile URL and contribution wording. Nothing is guessed.
- [ ] The user has confirmed the GitHub account and the repository name.
- [ ] Hugging Face: the user is signed in where the post will be made (browser), or will post it themselves.
- [ ] Optional, only if the Mac is idle: `OneVoiceMac/Beta23/tests/keys_when_idle.sh`. It refuses to run if the Mac was used in the last 5 minutes, and it writes a new timestamped log. If it can't run, the gap stays as described in the post.

## 1. Fill in the values (local)
```bash
cp Submission23/release/release_values.template.json Submission23/release/release_values.json
# edit YOUR_NAME, YOUR_PROFILE_URL (https), GITHUB_OWNER, GITHUB_REPO, RELEASE_TAG; leave HF_DISCUSSION_URL empty for now
VALS=Submission23/release/release_values.json
OWNER=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['GITHUB_OWNER'])" "$VALS")
REPO=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['GITHUB_REPO'])" "$VALS")
TAG=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['RELEASE_TAG'])" "$VALS")
STAGE=GitHub_Staging_Release_v3r2_20261215
python3 Submission23/release/fill_placeholders.py "$VALS" Release_Filled --repo "$STAGE/onevoice"
```

**What the filler derives** from the values:

| Value | Built from |
|---|---|
| `CODE_URL` | `https://github.com/$OWNER/$REPO` |
| `MEDIA_BASE` | `https://raw.githubusercontent.com/$OWNER/$REPO/$TAG/media` (pinned to the tag) |
| `VIDEO_URL` | `…/releases/download/$TAG/OneVoice_2.3beta_demo_v3.mp4` |

**Safety rules in the filler:**
- It fails on any unfilled `{{…}}` except `HF_DISCUSSION_URL`.
- `HF_DISCUSSION_URL` is accepted only if it has the form `https://huggingface.co/XHToken/Spark-X2.6-4B-GGUF/discussions/<n>`. Anything else is ignored and the placeholder stays visible.
- It never edits the originals.

## 2. Check the filled repository (local)
```bash
cd Release_Filled/onevoice
grep -rnoE "\{\{[A-Z_]+\}\}" . | grep -v -e HF_DISCUSSION_URL -e fill_placeholders.py   # must print nothing
python3 ../../Submission23/release/secret_scan.py . ; echo "(every count must be 0)"
find . -type f ! -name MANIFEST.sha256 | LC_ALL=C sort | xargs shasum -a 256 > MANIFEST.sha256
PY=/path/to/python3.10+ ./repro/run_offline_checks_23.sh
cd ../..
```

## 3. 🔓 Create the public GitHub repository and Release (once; check first that neither exists)
```bash
gh repo view "$OWNER/$REPO" >/dev/null 2>&1 && { echo "repo already exists: stop"; exit 1; }
cd Release_Filled/onevoice
git init -b main && git add . && git commit -m "OneVoice 2.3.0-beta"
gh repo create "$OWNER/$REPO" --public --source . --push
gh release view "$TAG" -R "$OWNER/$REPO" >/dev/null 2>&1 && { echo "release already exists: stop"; exit 1; }
A=../../$STAGE/release_assets
(cd "$A" && shasum -a 256 -c SHA256SUMS.txt) || exit 1
gh release create "$TAG" -R "$OWNER/$REPO" \
  "$A/OneVoice-2.3.0-beta-public.zip" "$A/OneVoice_2.3beta_demo_v3.mp4" \
  "$A/OneVoice-Beta-2.3.0-macOS-adhoc-signed.zip" "$A/SHA256SUMS.txt" \
  --title "OneVoice 2.3.0-beta" \
  --notes "Experimental beta. Ad hoc signed (Gatekeeper will warn). Unpack the app ZIP with: ditto -x -k OneVoice-Beta-2.3.0-macOS-adhoc-signed.zip . — then: codesign --verify --strict --deep 'OneVoice Beta.app'. See README for limits; stable fallback is 2.2.0."
cd ../..
```

**Check every link while logged out.** Each should return 200 or 302:
```bash
for u in $(grep -oE 'https://[^ )>]*' Release_Filled/HF_POST_filled.md | grep -E 'raw.githubusercontent|releases/download|github.com/'"$OWNER" | sort -u); do curl -sIL -o /dev/null -w "%{http_code} $u\n" "$u"; done
```

**Verify the downloaded app ZIP.** Use macOS `ditto`, not a generic unzip tool, which can break bundle attributes:
```bash
T=$(mktemp -d); gh release download "$TAG" -R "$OWNER/$REPO" -p 'OneVoice-Beta-2.3.0-macOS-adhoc-signed.zip' -D "$T"
ditto -x -k "$T/OneVoice-Beta-2.3.0-macOS-adhoc-signed.zip" "$T/app" && codesign --verify --strict --deep "$T/app/OneVoice Beta.app" && echo "signature OK"
shasum -a 256 "$T/app/OneVoice Beta.app/Contents/MacOS/OneVoiceBeta"   # expect 934e70166f23db47b21bfd246ec5e9b6fe90444dbf15f7bf00b4502752805a0e
```

## 4. 🔓 Post on Hugging Face (once)
1. **Where:** the Discussions of the **GGUF repository we actually ran**: https://huggingface.co/XHToken/Spark-X2.6-4B-GGUF/discussions/new. The rules say to publish where "the model you used" lives.
2. **Title:** the contents of `Release_Filled/HF_TITLE.txt`.
3. **Body:** the contents of `Release_Filled/HF_POST_filled.md`.
4. **Preview before publishing:**
   - images render;
   - the video link opens;
   - no `{{` is left.
5. **Publish once.** Then put the discussion URL into `HF_DISCUSSION_URL` in `release_values.json`. The filler accepts only `https://huggingface.co/XHToken/Spark-X2.6-4B-GGUF/discussions/<n>`.
6. **Required Like:** click ❤️ Like on the **base model page https://huggingface.co/XHToken/Spark-X2.6-4B**, which is the page the rules link to. Starring Spark-X2.6 and SkillHub on GitHub is optional.

## 5. 🔓 Register on GitHub Discussion #35 (once)
```bash
python3 Submission23/release/fill_placeholders.py "$VALS" Release_Filled_Reg --registration
```
Post `Release_Filled_Reg/GITHUB_35_REPLY_filled.md` once, as a comment on https://github.com/XHToken/Spark-X2.6/discussions/35. Use the web UI, or `gh api graphql` with the `addDiscussionComment` mutation. Then record the comment URL.

## 6. After publishing
- **Check while logged out:** open the HF discussion and the #35 comment, and confirm the text, images, video and code are all visible.
- **Updates:** keep later updates in the same HF discussion. Never edit the frozen experiment records.
- **Records:** save all command output to `Submission23/release/logs/publish_<timestamp>.txt`. Record the four public URLs and the SHA-256 of every uploaded file.
- **Prize contact:** ifly_opensource@iflytek.com. Send personal details only privately.
