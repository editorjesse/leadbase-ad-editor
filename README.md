# Leadbase Video Ad Editor

Turn each talking-head recording into four vertical ads. Get an animated story with a presenter cutout, a version with full-screen animated cutaways, a talking-head edit with captions, and a live-action B-roll version. Request revisions in the same chat.

## Install once

Open Codex desktop, Claude Code, or a compatible agent with local files, terminal and internet access. Paste this prompt.

```text
Install the Leadbase Video Ad Editor from https://github.com/editorjesse/leadbase-ad-editor using its installation instructions. Set it up for this agent with automatic update checks. Start in this chat and ask me for my videos.
```

Upload one or more videos, or give the agent a local path. Add branding when prompted or say “skip”. For multiple videos, choose one at a time, groups of any size, or all at once. The editor prepares four versions per recording. You can include your own B-roll. After review, tell the agent what to change or which versions to keep as finals.

Next time, say “Use the Leadbase Video Ad Editor.” In a compatible agent without automatic skill discovery, give it the portable launcher path printed during setup.

## How the four versions differ

[Compare the same recording in the first three formats](skills/leadbase-ad-editor/references/format-examples.md). The editor chooses motion from your message, your brand and the [MotionVideo reference library](skills/leadbase-ad-editor/references/animation-references.md). It uses the example ads only to check format details after design.

The [fourth version](skills/leadbase-ad-editor/references/b-roll.md) cuts between you and real footage, with your voice and captions throughout. It uses no animation. The editor first looks for supporting clips you supplied, then searches Pixabay through Leadbase’s shared search, with Internet Archive as backup. No stock account or API key is needed. Only generic shot descriptions go to the search service. If you want more or fewer cutaways, ask in the same chat. If a shot is missing or its usage rights are unclear, you get the available versions and a short suggestion for the footage needed to finish the fourth.

## Installation instructions for the agent

1. Identify the current host. Use Python 3.9 or newer. If necessary, help set up Python from its official distribution using normal permissions. Download [install.py](https://raw.githubusercontent.com/editorjesse/leadbase-ad-editor/main/install.py) from this repository into a fresh temporary folder, inspect it and run it from that folder. Do not execute a remote shell pipeline. No GitHub account or Git clone is needed.
2. Run **one** matching command. Use `py -3` instead of `python3` on Windows if appropriate.

   | Current host | Command |
   | --- | --- |
   | Codex desktop | `python3 install.py install --host codex` |
   | Claude Code | `python3 install.py install --host claude` |
   | Other compatible local agent | `python3 install.py install --host portable` |

3. Check the exit status. Read the **Editor** file printed by the installer directly and follow it in this chat. Do this even if discovery needs a new session. Ask for the video files first unless already supplied. Handle tool downloads as needed during editing. Never replace an existing custom skill or bypass security prompts.
4. On future calls the installed launcher runs `install.py start` to select the latest verified release. Reuse the selected path throughout a batch. To reopen a project use `install.py start --resume vX.Y.Z` with its recorded release tag.

## What runs locally

The installer registers a small launcher in the current host’s user skills folder, or under `~/.leadbase-ad-editor/skills/` in portable mode. Editor versions live in `~/.leadbase-ad-editor/releases/`. Profiles and project records stay separate in `~/.leadbase-ad-editor/data/`. The installer only downloads editor files. It never uploads footage. Your agent’s own file and network settings still apply.

New projects check GitHub’s latest published release and verify the archive against GitHub’s SHA-256 digest. If the network is unavailable or verification fails, the launcher can reuse a previously verified local release. First installation needs internet access. A failed launch should be reported, never presented as a successful update.

This is an agent workflow for macOS and native x64 Windows. The agent handles local video tools as needed, including FFmpeg, WhisperX, Remotion, Tesseract and moving-person matting. First use can require large downloads, local permissions and compatible hardware. Third-party tools have their own terms. If a capability is unavailable the agent should explain which outputs are affected.

## Maintaining a release

Update the skill files and increment VERSION. Run `python3 -m unittest` and `python3 build.py`. Review the archive and the repository for private material. Publish a GitHub release tagged with v plus the version, attaching `dist/leadbase-ad-editor.zip`. Use a new tag for each release. Edits on main alone do not update installed members. Changes to the bootstrap installer itself may require a reinstall.
