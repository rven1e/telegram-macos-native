# Dictator Native — development build (macOS)

**Experimental, unofficial source preview.** Not an official Telegram product or an installable release. The private prototype worked on a Mac using two apps signed by the same developer. This public generalization has not been built from a clean checkout yet; the upstream macOS checkout and its Telegram-iOS submodule had compatibility differences on the development machine. Do not rely on this preview for production, and don't install it over an official client.

## Why native?

Hermes runs as a local macOS Python process, instead of running Debian in a VM. The companion Telegram app passes requests to the signed Dictator app. The model providers exercised in the original prototype were ChatGPT account sign-in, LM Studio, and an OpenAI-compatible endpoint. Scoped Telegram actions are supported; the full VM plugin catalog (including Deep Memory) is not yet ported. No model weights or user records are distributed.

**Security tradeoff:** running Hermes as the logged-in user is not equivalent to VM isolation. Do not disable signature checks, change OS protections, or approve actions you do not expect. Only connect the account after you have reviewed both builds. Use a separate test profile if possible. Do not run untrusted tools/plugins.

## 1. Get your own credentials and signing identity

- Install full Xcode and its command-line tools. In Xcode → Settings → Accounts, sign in using your own Apple Account. Choose your Personal Team (free or paid) → Manage Certificates → create **Apple Development**. Use the same identity for both apps. Obtain the ten-character Team ID from Xcode/account settings. If you have several signing identities, choose the correct one explicitly when building.
- Visit [my.telegram.org/apps](https://my.telegram.org/apps), sign in to your own account and create an API application. Use your own **API ID and API hash** ([Telegram's guide](https://core.telegram.org/api/obtaining_api_id)). Never publish your API hash, private signing key, certificates, model keys, sessions, or logs. Do not use Telegram's built-in verification credentials for a distributed fork.
- Pick a unique reverse-domain bundle prefix, for example `com.yourname.dictatornative`. Do not use Telegram’s IDs, name or logo when distributing a fork. No public binary is offered here. Follow [upstream fork requirements](https://github.com/TelegramMessenger/telegram-macos#forking) and the licenses.

## 2. Get the source

```sh
git clone --recurse-submodules --branch native-macos-preview https://github.com/rven1e/telegram-macos-native.git
cd telegram-macos-native
```

The Git submodule `tools/agent-harness` points to the matching Dictator Native commit. Do not independently update either project during this preview.

Install the dependencies described in [INSTALL.md](INSTALL.md), including the full Xcode toolchain, Homebrew and Rust. Run the upstream setup script only after inspecting its contents. The build may need Rosetta for build dependencies.

```sh
sh scripts/setup_build_env.sh
python3 native-preview/configure.py
```

The configuration script requests your Team ID, bundle prefix and Telegram API credentials interactively. It updates only the template source files. **Do not commit the resulting local changes.** It never reads your Keychain or Telegram account data. The checked-in API ID/hash are placeholders and must be replaced before signing or using the apps.

## 3. Install local Hermes

Follow the official [Hermes Agent setup instructions](https://github.com/NousResearch/hermes-agent), choosing a local macOS install rather than a VM. This preview expects the Hermes Python environment at `~/.hermes/hermes-agent/venv/bin/python`. Verify that this executable exists and that Hermes is installed in that environment. Local Dictator profiles are kept separately in its application support folder.

## 4. Build (development only)

Use a fresh checkout and leave the two original apps untouched. Follow the upstream native-library setup in `INSTALL.md`:

```sh
DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer \
CMAKE_POLICY_VERSION_MINIMUM=3.5 \
sh scripts/configure_frameworks.sh
```

Open `Telegram-Mac.xcworkspace` (not the standalone Xcode project). Use scheme Telegram, configuration Debug, and your own signing team. You can also try:

```sh
xcodebuild -workspace Telegram-Mac.xcworkspace -scheme Telegram -configuration Debug build
cd tools/agent-harness
./build.sh
```

`build.sh` requires an Apple Development identity; if several are installed, set `CODESIGN_IDENTITY` to the desired identity. Output is `bin/Dictator.app`. Run both paired development applications manually in a test environment. Do not replace the official Telegram installation. Open Dictator and use its Connect permission flow in the companion client, then choose a model. Use model credentials only in the normal app login/settings flow.

## 5. What to test

- Both code signatures identify the intended developer team, and mismatched/unsigned peers are rejected.
- Pairing requires permission on Telegram. Read actions are scoped; sending and other writes require their intended user confirmation.
- A simple synthetic Hermes prompt works with the chosen provider; don't use private chat content for the first test.
- No Linux VM processes or disk are created by the native path.
- Check data directories and ensure no upstream update feed will replace the development build.

## Known limitations

This is a code snapshot for review, not a reproducible release. The previous local build used a working tree with additional upstream/dependency differences inside Telegram-iOS and a Sparkle build adjustment, uncommitted build artifacts and native libraries. Only the reviewed native adaptation in the two forks is committed here. The Sparkle minimum deployment target patch is included in `native-preview/sparkle.patch` for a toolchain that needs it; inspect and apply it in the Sparkle submodule if required. The Telegram-iOS pin must be reconciled against the public upstream before a full clean build can be certified. Do not blindly copy the private machine's working tree. Report compiler errors against the exact pinned commits.

No public release or upstream pull request has been submitted. Contributions should contain source-only changes with no credentials or personal configuration.
