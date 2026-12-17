# Project files, approval, and completion cleanup

## Delivery and support locations

Use the main project's lowercase `exports/` folder for approved finals. Keep its files flat and recording-prefixed, for example `IMG_3253-01-animated-background.mp4`, `IMG_3253-02-animated-cutaways.mp4`, `IMG_3253-03-talking-head.mp4`, and `IMG_3253-04-b-roll.mp4`.

```text
Main project/
  raw footage/                     canonical recordings and supplied source material
  exports/                         approved finals only

Support workspace/                 configured permanent store, otherwise chat workspace
  Brand/                           reusable profile, logos, fonts, licenses
  Tools/                           shared runtimes, environments, models, toolchain record
  Videos/
    recording-name/
      project.json                 source paths/hashes, decisions, approvals, final hashes
      Working Files/
        Review/                    current review MP4s, canonical style names
        Versions/                  superseded drafts
        cache/                     disposable job caches where supported
        ...                        editable projects, transcripts, renders, diagnostics
```

Prefer a configured permanent support root from the installed skill or user instructions, and keep brand settings and project/approval records there across chats. Otherwise use the active chat's workspace when it differs from the main delivery folder, or a clearly identified sibling `<project-name>-ad-editor/` support workspace when both coincide. Keep support settings and approval records there after cleanup. Do not move an existing kit installation or create a second dependency installation. Respect explicit user locations. For new projects, the main folder should finish with only `raw footage/` and `exports/`; this layout does not authorize deleting unrelated/pre-existing files.

With a configured permanent root, use `Brands/<brand-slug>/brand-profile.json` and its assets, plus `Projects/<project-id>/Videos/<recording>/project.json` and per-recording `Working Files/`. Reuse existing records only when they identify the same main delivery folder. A `shared-tools.json` registry may point to existing installations elsewhere; leave those installations and symlinks in place. Load saved brand/project/tool paths before setting up a new chat. Record current absolute root, brand-profile, and tool-registry paths in project metadata. On an authorized migration, verify copies and approval/hash preservation, update current pointers, retain dated old-location history, then remove only the verified old copies. Do not move shared tools with the records or re-create transient brand/approval copies.

Store the resolved release tag from VERSION as workflow_version in each new recording record. For future revisions, use the recorded release. Create folders only when used. Reuse canonical recordings already in `raw footage/`; do not make an extra `Originals/` copy by default. If importing from elsewhere, preserve that source and copy into `raw footage/` only if needed for the requested archive. Compare hashes before reusing an existing name; never overwrite a different source. Preserve supplied scripts, artwork, licenses, and sidecars that are still needed.

Use one descriptive recording project per source. Keep all editable media, scene source, captions, timing data, diagnostic audio/images, and render scratch under its `Working Files/`. No separate review app or review server is needed. Keep the current style files in `Working Files/Review/`; render to temporary files and replace them only after successful verification. Keep superseded versions under `Working Files/Versions/`. A main-project `Review/` folder is optional and temporary, never the approved destination.

## Approval and exact versions

Only approved versions belong in `exports/`. Verify the exact reviewed file, then copy it to `{recording}-{style}.mp4`. Retain the recording, style, destination, SHA-256, actual user approval text/date, and any earlier approval history in `project.json`. Approval of one style does not approve the others. Keep an earlier approved final until its replacement is explicitly approved; do not overwrite it with a draft or erase the earlier approval record. A filename collision with another recording/project is an error, not permission to overwrite.

Use `original` and `original_sha256` for the surviving canonical recording. Keep reusable brand decisions in the configured brand folder (`Brand/` without a permanent-store configuration); keep recording-specific edits, caption corrections, source ranges, limitations, provenance/credits, and approval records in compact project metadata. These records survive removal of working files and duplicate raw backups.

## Managed project helper

Resolve `scripts/project_files.py` from this skill. Run outside `Working Files/`, using quoted absolute paths or argument arrays. Typical calls:

```text
python <skill>/scripts/project_files.py init <managed-recording-support-folder> --source <recording> --delivery-root <main-project-folder>
python <skill>/scripts/project_files.py seal <recording-project> --approval-text <exact-user-approval> --approved-by <user> --ffprobe <ffprobe-executable>
python <skill>/scripts/project_files.py plan-cleanup <recording-project>
python <skill>/scripts/project_files.py clean <recording-project> --approved --processes-stopped --confirm-work <exact-recording-project/Working Files>
```

`init` atomically claims a new support project, reuses or safely imports the recording into the main project's `raw footage/`, and records `final_export_folder` as the main `exports/`. It creates no duplicate `Originals/` or `Final Videos/` folder. Set `choices.cleanup_authorized` from actual setup/current/standing authorization; initialization alone does not authorize deletion.

Promote approved copies before `seal`. `seal` checks native 1080x1920 H.264/AAC streams, positive consistent duration/frame rate, final hashes, and available current review hashes. Supply the actual approval text when registering a newly approved set; without it, existing matching approval records are required. Sealing retains approval data and marks the approved set complete. It does not replace speech, picture, caption, sound, or playback review. Never weaken checks to conceal a blocked style.

`plan-cleanup` verifies the surviving original, all intended approved final hashes, project identity, canonical working path, and absence of nested mounts. `clean` requires recorded cleanup authorization plus completion/stopped-process flags and the exact managed working path. It removes only that recording's `Working Files/`; child symlinks are unlinked without traversing their targets. Use the bounded checks below for other disposable copies/caches. If a helper rejects a path, investigate the exact mismatch; do not bypass it with broader deletion.

Resume earlier three-style projects with their recorded release. Never add a missing fourth file to a historical approval. Older projects may retain different layouts. Inspect their approved manifests and surviving originals before recording the actual `original` and `final_export_folder` paths. Preserve their approval history. For an explicitly requested legacy naming scheme, record `final_filenames` as a map from the intended canonical style names to their actual distinct filenames in the recorded final folder; otherwise keep the recording-prefixed default. Do not infer that an old export is a draft or rename/move unrelated files merely to match the new default.

## Chat delivery

Subject to the user’s export preferences, deliver the four review files as they become available with clear style labels and clickable absolute paths. Use supported inline previews only when the user allows them. After approval, link `exports/` and the approved recording-prefixed files. Keep drafts/editable files during unresolved review. A pending fourth style does not block review of 01–03. Keep its slot open until resolved. If the user explicitly drops B-roll, record their exact instruction in `choices.omit_b_roll_request` and remove only `04-b-roll.mp4` from `expected_exports` before sealing the remaining set. Never infer this choice from missing footage. Offer revisions in chat. Explicit approval can use any clear wording.

Use the batch size and review preference from intake. All-at-once jobs continue without a pause between recordings. Carry brand identity and requested series conventions across the batch. Choose the action for each recording from its own claims and evidence. Reuse research where the same mechanism fits. Approving one set allows its promotion; batch cleanup waits until all current intended versions in the project are approved. Do not remove another recording's review files or a cache it still needs.

## Completion cleanup

Follow actual setup/current/standing cleanup authorization. Honor requests to keep editable work. Do not add another approval gate when applicable authorization already exists. Without authorization, finish exports/verification and ask before deletion. Silence, a reaction, partial approval, or a structural check does not approve all versions.

After all intended versions are approved:

1. Verify each canonical raw hash and each exact approved export hash. Preserve final paths/hashes, approval text/date/history, source decisions, useful provenance, and brand settings outside disposable folders. Warn once that future revisions may require rebuilding from raw footage.
2. Stop only this project's processes and release its file handles. Inventory exact disposable paths in the main project, managed support store, and any temporary chat workspace. Do not kill shared tools, scan-delete unrelated files, or follow links into other projects.
3. Run the managed helper for each recording's `Working Files/`. Remove other inspected project-specific render scratch, old drafts, and review copies, including a temporary main-project `Review/` folder once all its contents are confirmed disposable. Leave other projects' files alone; remove empty containers only when empty.
4. Remove duplicate raw backups only after hashing them against the surviving canonical recordings and confirming all needed source material has another preserved copy. Delete only verified duplicate files; remove their folders only when empty. Update `original` and retained records to the surviving source paths before deleting a referenced backup. Preserve canonical footage and external originals that are not verified disposable duplicates.
5. Remove regeneratable project-only tool caches when no active/unapproved recording or other project needs them. Check actual ownership and contents. Preserve shared tools, Python environments, node_modules, browser installations, model weights, shared caches, and toolchain configuration even if a folder is named `cache`. Never delete an entire `Tools/`, follow a shared-tools symlink, or clear global caches as project cleanup. Keep reusable brand settings/assets/fonts/licenses and approval records.
6. Reject symlinked/replaced deletion roots and nested mounts. Bound each removal to the inventoried project paths, work from outside those paths, and never broaden a deletion after a failed guard. Verify raw/export hashes again after cleanup. Save a compact cleanup record with removed paths/bytes and retained locations, then report completion and any related files deliberately retained.

After cleanup, the main project retains canonical `raw footage/` and approved `exports/`. The support workspace retains only reusable brand/shared-tool material and compact project/approval/cleanup records. Future edits can recreate `Working Files/` from the preserved source/profile; do not promise editability from MP4s or deletion of chat/account memory. Do not publish ads or change cloud permissions.
