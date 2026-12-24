# Experimental direct extraction — NX809J / RR 17

Branch: `nx809j-rr17-vendor-extract-exp`. This is an **unvalidated source-vendor migration**, not an installable release.

The normal `nx809j-rr17` remains the boot-tested 11.5.6 stock-derived hybrid with eight native SM8850 V5 files. Do not change that branch, the signed release workflow, or the rollback ZIPs during this experiment.

## Inputs and provenance

Use the exact locally obtained 11.5.6 MR1 GB vendor image pinned in [vendor-delta.json](vendor-delta.json), or the original raw super.img containing it. The device-tree extractor checks its size, SHA-256, AVB integrity and EROFS before reading blobs. No delta, whole vendor image, or fresh proprietary bytes are uploaded by this change. The source listing is a conservative candidate, not a completed debloat.

The existing LineageOS-style extractor and original vendor makefiles are retained for reference. The new workflow generates `proprietary/vendor/…`, `Android.bp`, `Android.mk`, `BoardConfigVendor.mk` and `NX809J-vendor.mk` in a separate staging root. It refuses missing declared files instead of copying old stock files. Do not replace the committed vendor tree until the generated recipes and manual build overrides have been reconciled.

## Source parity gate

- Preserve the eight V5 display targets as source builds; retain their exact pinned contract and ZTE display AIDL, SDM extension, Snapalloc, demura and stock color/brightness data.
- The two removed stock AIDL V1 files (ZTE camera transfer and Nook modem) are migrated to the July versions V3 and V2, respectively; assess consumers and interface manifests before compilation and at runtime.
- Include newly added July camera, touch, acoustic, runtime services and ancillary data for baseline parity before evaluating removals.
- Retain the existing kernel/ODM/DLKM baseline, recovery input fixes, and RedMagicControl. The pump/fan kernel interfaces, ODM init triggers, hwcontrol, trigger_map, charge separation, GPU profiles, gaming GPP and vendor gameperfd source module are required, not disposable test blobs.
- Confirm init service definitions, VINTF, SELinux labels, file ownership/modes, firmware symlinks and mount points; generated blobs alone are not proof of bootability.
- Audit the stock-unlisted and direct device makefile reference reports. Some files are supplied by source, some are generated or custom, and others may require additional audited blob entries. Do not remove by filename or simply include every file.
- Compare generated Soong rules with the old rules (manual overrides, module renames, source-built replacements, init/VINTF fragments, PCF bypasses and duplicate install targets). Only then integrate a reviewed tree.
- Compile and check installed V5 hashes, VINTF and dynamic dependencies before testing a signed source-vendor UPDATE. The existing nx809j/nx809j-ota path still packages the hybrid vendor and must not be mistaken for a test of a source-built vendor.
- Test boot, SELinux enforcing, display modes, front/rear cameras, fingerprint, GPS, Wi-Fi/BT/cellular, audio, charging, cooling, triggers, haptics, GPU/game modes, GPP, recovery and long soak. No source-vendor OTA or runtime claim until those gates have been met.

See the device branch's `tools/vendor-extraction/README.md` for extraction commands and report details. Raw image integrity is not OEM-signing authenticity proof.
