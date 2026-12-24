# NX809J vendor — Resurrected Remix 17

RR branch: `nx809j-rr17` (Android 17 system, stock-derived Android 16 vendor).

The default RR runtime vendor is the audited REDMAGIC OS **11.5.6 MR1 GB**
(July 9, 2026) plus the same eight source-built native SM8850 V5 display
binaries. See [11.5.6 firmware guide](firmware/11.5.6/README.md) and the
[RR device tree](https://github.com/austineyoung2000/android_device_nubia_NX809J/tree/nx809j-rr17).

The actual stock vendor migration happens during UPDATE packaging, not during
`m vendorimage`. The build-time vendor proprietary modules, source exclusions,
V5 contract and kernel/ODM/DLKM donor remain unchanged. The local delta or
verified stock vendor image is supplied by the developer; neither is stored
in Git. The normal `nx809j` builder selects 11.5.6 automatically and verifies
all eight V5 hashes, EROFS metadata, VINTF and signed payload partitions.

Boot-tested on the maintainer's NX809J with SELinux enforcing, all four fixed
refresh modes, Auto configuration, camera/camera audio and incoming SMS.
Calls/data, sustained load and longer-term soak remain unverified. UPDATE only;
no tested clean/EDL migration or stock-to-RR shortcut is implied.

Rollback: `nx809j-rr17-display-exp` (11.0.18 V5). Historical migration:
`nx809j-rr17-vendor-11.5.6-exp`. The separate `lineage-23` branch is untouched.

## Experimental self-extraction

This branch stages a Muppets-style 11.5.6 vendor candidate from locally verified firmware. See [source extraction and validation](firmware/11.5.6/source-extraction.md). The existing committed build inputs are intentionally unchanged until the candidate is reviewed; this is not a source-vendor release or a debloat.
