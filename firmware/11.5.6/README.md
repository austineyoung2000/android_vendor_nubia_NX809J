# NX809J 11.5.6 MR1 GB vendor baseline (RR 17)

The RR-specific `nx809j-rr17` branch uses the boot-tested July 9, 2026 Android
16 vendor with the native SM8850 V5 display overlay. The signed experimental
UPDATE booted on physical NX809J hardware with SELinux enforcing; fixed
60/90/120/144 Hz modes, Auto configuration, camera and camera audio, incoming
SMS, and idle thermal readings were confirmed by the maintainer. Dynamic Auto
switching, active cellular calls/data, gaming, and long-term soak are not
fully validated. The acoustic service is declared as an on-demand HAL, not a
required always-running process. The 11.0.18 V5 rollback branch and historical
11.5.6 experimental branch are preserved. No proprietary stock image or
binary delta is published here, only recipes, hashes and review tooling.

## What changed

The measured stock vendor comparison is 3,767 identical, 323 modified, 51 added
and 9 removed content/symlink paths. See [vendor-path-changes.tsv](vendor-path-changes.tsv)
for the complete 383-path inventory, and [vendor-delta.json](vendor-delta.json)
for the exact old/new image sizes and SHA-256 pins. The vendor and ODM build
properties identify NX809J/canoe, Android 16 SDK 36. The new EROFS vendor, ODM and
both DLKM images passed their filesystem and individual AVB hashtree checks.
The stock composer has the same DT_NEEDED set, the six measured SDM/drm
libraries and GPU tonemapper are identical. Display configuration XML,
camera/modem AIDL interfaces, firmware and vendor SELinux policy changed.
Those changes require runtime checks; no ABI guarantee follows from equal
dependency names. The July 9 vendor AVB footer fingerprint differs in build
time from its internal build.prop. Local hashtree integrity is not OEM key
authentication.

## Obtain the stock images manually

Use your own trusted extracted NX809J 11.5.6 MR1 GB EDL firmware and the pinned
11.0.18 GB RR donor; do not flash either as part of this extraction.
From a built RR source tree:

```bash
BIN="$PWD/out/host/linux-x86/bin"
FW="/path/to/extracted/11sPro_11.5.6MR1GB"
WORK="$HOME/nx809j-11.5.6-vendor-audit"
mkdir -p "$WORK/images"
SUPER="$FW/super.img"
if [[ $(od -An -tx1 -N4 "$SUPER" | tr -d ' \n') == 3aff26ed ]]; then
    "$BIN/simg2img" "$SUPER" "$WORK/new-super.raw.img"
    SUPER="$WORK/new-super.raw.img"
fi
"$BIN/lpdump" "$SUPER"
for part in vendor odm vendor_dlkm system_dlkm; do
    "$BIN/lpunpack" -p "${part}_a" "$SUPER" "$WORK/images"
done
sha256sum "$WORK/images/"*.img
```

Verify the candidate vendor against the JSON pin. Use `avbtool verify_image`
with a `vendor.img` alias to verify its hashtree. Never use a differently
identified firmware build, patched bootloader, or an image from a different
device.

## Two build inputs, identical validated target

**Delta:** with the old donor vendor extracted, run
`bash firmware/11.5.6/make-delta.sh OLD_VENDOR.img NEW_VENDOR.img`.
The script encodes XDelta and decodes it locally to check the exact target
hash, then publishes the delta to
`~/.cache/nx809j/vendor-11.5.6/vendor.xdelta`. The audited example was 109 MiB.

**Manual direct image:** skip XDelta and set
`NX809J_VENDOR_1156_IMAGE=/absolute/path/to/vendor_a.img` in the normal RR
packaging command. The helper copies that input read-only and verifies the
same exact target SHA-256 and AVB hashtree. Both routes still require the
pinned old RR donor and a matching completed RR target-files/EDL staging kit.
Both use the exact same eight V5 output hashes from native-display-v5.json.
The device tree's native V5 helper verifies the full stock-derived
filesystem metadata against the rebuilt vendor plus eight replacements.

Use the matching RR `nx809j-rr17` manifest. The ordinary `nx809j` helper
builds a donor staging kit and automatically generates a signed 11.5.6 V5
UPDATE after the strict metadata, VINTF and payload checks. Run
`nx809j-ota --native-v5 --update --vintf-only` for compatibility preflight
alone, or `nx809j-ota --native-v5 --update` for a signed UPDATE from matching
completed artifacts. No build or packaging command flashes the device.
Cleanup after a successful ordinary build keeps the current and two previous
completed build generations; archive a known-good rollback separately.
Do not mistake the staging kit for an updated vendor EDL release.

## Source blob review (manual source-built vendor development)

The hybrid build intentionally leaves existing Soong/prebuilt definitions
unchanged to preserve V5. Do not overwrite a working blob tree or silently
regenerate Android.bp: NX809J has custom blob fixups, source exclusions, Soong
namespaces and a pinned display contract. To evaluate the stock-to-stock
changes against the current checked-out proprietary vendor tree:

```bash
python3 vendor/nubia/NX809J/firmware/11.5.6/review-proprietary.py \\
  --old-image /path/to/old/vendor_a.img \\
  --new-image "$WORK/images/vendor_a.img" \\
  --vendor-repo "$PWD/vendor/nubia/NX809J" \\
  --bin "$BIN" \\
  --output "$WORK/source-blob-review" \\
  --export-candidates
```

Review.tsv identifies paths that are tracked, unchanged stock equivalents,
already customized, added/removed, changed ELF dependencies, policy/firmware
or V5 pins. It only exports existing stock-identical modified regular files
with unchanged DT_NEEDED/SONAME lists to a separate candidate folder;
it never writes or commits the actual vendor repo. Equal imports are not ABI
verification. For a conventional source-vendor port, create independent
device and vendor review branches, merge reviewed candidates and explicitly
audit the removed camera-transfer and modem V1 AIDL modules, new VINTF/init
services, policy, and ODM/kernel/firmware pairs. Use the existing device
extract-files.py blob fixups and setup-makefiles.py in that isolated review
checkout, inspect generated diffs and retain native-display-v5.mk and its
exclusions. Do not publish proprietary blobs without permission.

## Companion partition audit before flashing

```bash
python3 vendor/nubia/NX809J/firmware/11.5.6/audit-companions.py \\
  --old-super /media/austin/0E52B44652B433F51/11Pro/rr-mine/super.img \\
  --new-images "$WORK/images" \\
  --bin "$BIN" --work "$WORK" \\
  2>&1 | tee "$WORK/companion-partition-audit.log"
```

This compares pinned old ODM, vendor_dlkm and system_dlkm content with the
verified targets; it reports changed modules and module metadata. It only
reads firmware inputs and removes its temporary extracts. This is an audit,
not permission to mix incompatible kernel modules. The promoted, boot-tested UPDATE keeps boot, DTBO, vendor_boot, ODM and old
DLKMs unchanged. Evaluate module ABI and runtime logs before any future
companion partition migration.
