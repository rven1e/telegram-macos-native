#!/usr/bin/env python3
"""Personalize a fresh preview checkout. Never commit the resulting credentials."""
import getpass
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
FILES = [
    "Telegram-Mac/Telegram-Mac.entitlements",
    "Telegram-Mac/Telegram-Sandbox.entitlements",
    "Telegram-Mac/app/main.swift",
    "Telegram-Mac/packages-integration/hooks/ChatListUIHooksInstall.swift",
    "Telegram-Mac/packages-integration/hooks/LocalAgentHooksInstall.swift",
    "Telegram-Mac/packages-integration/hooks/WidgetEngineInstall.swift",
    "Telegram.xcodeproj/project.pbxproj",
    "TelegramShare/TelegramShare.entitlements",
    "packages/ApiCredentials/Sources/ApiCredentials/Config.swift",
    "tools/agent-harness/App/AgentHarnessApp.entitlements",
    "tools/agent-harness/App/Info.plist",
    "tools/agent-harness/Packages/LocalAgent/Sources/LocalAgent/AIAssistantService.swift",
    "tools/agent-harness/Packages/LocalAgent/Sources/LocalAgent/DictatorInstall.swift",
    "tools/agent-harness/Packages/LocalAgent/Sources/LocalAgent/LocalAgentClient.swift",
    "tools/agent-harness/Packages/LocalAgent/Tests/LocalAgentTests/LocalAgentClientTests.swift",
    "tools/agent-harness/Packages/LocalAgent/Tests/LocalAgentTests/LocalAgentLiveHooksTests.swift",
    "tools/agent-harness/Packages/LocalAgent/Tests/LocalAgentTests/LocalAgentPeerTrustTests.swift",
    "tools/agent-harness/Packages/LocalAgent/Tests/LocalAgentTests/LocalAgentSandboxFolderTests.swift",
    "tools/agent-harness/Sources/AgentHarnessApp/Dictation/DictationController.swift",
    "tools/agent-harness/Sources/AgentHarnessApp/Dictation/DictationPaster.swift",
    "tools/agent-harness/Sources/AgentHarnessApp/Dictation/DictationSettingsStore.swift",
    "tools/agent-harness/Sources/AgentHarnessApp/Dictation/DictationSilencer.swift",
    "tools/agent-harness/Sources/AgentHarnessApp/HarnessController.swift",
    "tools/agent-harness/Sources/DictatorSetup/DictatorRunner.swift",
    "tools/agent-harness/Sources/HarnessCore/BackgroundTasks.swift",
    "tools/agent-harness/Sources/HarnessCore/ChatGPT/ChatGPTAccount.swift",
    "tools/agent-harness/Sources/HarnessCore/ClientPeer.swift",
    "tools/agent-harness/Sources/HarnessCore/CrashReports.swift",
    "tools/agent-harness/Sources/HarnessCore/Dictation/DictationAudio.swift",
    "tools/agent-harness/Sources/HarnessCore/Dictation/DictationEventTap.swift",
    "tools/agent-harness/Sources/HarnessCore/Dictation/DictationSession.swift",
    "tools/agent-harness/Sources/HarnessCore/Harness+Lifecycle.swift",
    "tools/agent-harness/Sources/HarnessCore/HarnessPaths.swift",
    "tools/agent-harness/Sources/HarnessCore/MemoryIndex.swift",
    "tools/agent-harness/Sources/HarnessCore/ProxyServer.swift",
    "tools/agent-harness/Sources/HarnessCore/SecretStore.swift",
    "tools/agent-harness/Sources/HarnessCore/TelegramApps.swift",
    "tools/agent-harness/Sources/HarnessCore/Tools/MediaWorker.swift",
    "tools/agent-harness/Sources/HarnessCore/Updates/AppUpdates.swift",
    "tools/agent-harness/Sources/LoomWidgetKit/LoomWidget.swift",
    "tools/agent-harness/build.sh"
]
team = input("Apple Development Team ID (10 characters): ").strip().upper()
if not re.fullmatch(r"[A-Z0-9]{10}", team) or team == "YOURTEAMID":
    sys.exit("Enter your own Xcode team ID.")
prefix = input("Unique reverse-domain bundle prefix (e.g. com.example.native): ").strip()
if not re.fullmatch(r"[A-Za-z][A-Za-z0-9-]*(?:\.[A-Za-z][A-Za-z0-9-]*){2,}", prefix) or prefix in {"org.dictatornative", "ru.keepcoder.Telegram"} or prefix.startswith("org.telegram."):
    sys.exit("Use a unique reverse-domain identifier, not an official Telegram identifier.")
api_id = input("Your Telegram API ID: ").strip()
api_hash = getpass.getpass("Your Telegram API hash (hidden): ").strip()
if not api_id.isdecimal() or not 0 < int(api_id) <= 2147483647 or not re.fullmatch(r"[0-9a-fA-F]{32}", api_hash):
    sys.exit("Use your own valid Telegram API ID and 32-character API hash.")
updates = []
for path in FILES:
    target = ROOT / path
    original = target.read_text(encoding="utf-8")
    result = original.replace("YOURTEAMID", team).replace("org.dictatornative.telegram", prefix+".telegram").replace("org.dictatornative.agent", prefix+".agent")
    if path == "packages/ApiCredentials/Sources/ApiCredentials/Config.swift":
        result,n = re.subn(r"(public static var apiId:Int32\s*\{\s*return\s+)0", lambda match: match[1]+api_id, result, count=1)
        if n != 1 or "YOUR_API_HASH" not in result: sys.exit("Expected clean API placeholders; use a fresh checkout.")
        result = result.replace("YOUR_API_HASH", api_hash)
    if result == original: sys.exit("Expected preview placeholders in "+path+"; use a fresh checkout.")
    updates.append((target,result))
for target, result in updates:
    target.write_text(result, encoding="utf-8")
print("Configured paired bundle IDs and team locally. Do not commit or share the personalized source.")
