# NX809J 11.5.6 MR1 GB experimental vendor migration

This branch keeps the existing V5 contract and proprietary build definitions unchanged.
It adds a VCDIFF recipe for the audited 11.0.18 donor and 11.5.6 vendor image.
No proprietary delta bytes are checked into the public repo: generate the local
cache from your own extracted firmware with `bash firmware/11.5.6/make-delta.sh OLD_VENDOR.img NEW_VENDOR.img`.
The generator decodes and checks the exact target image SHA-256 before publication.

The experimental device/OTA tooling checks the donor and reconstructed target,
then repacks the target with the original eight pinned phone-tested V5 files.
The V5 files and pinned native hardware revisions are unchanged. Old ODM, DLKM,
kernel, boot, vendor_boot and other static partitions remain unchanged for the
first vendor-only experiment. This is not a boot-tested firmware upgrade.
Validate staged VINTF and audit old versus new ODM/DLKM and kernel compatibility
before any signed test OTA is considered for flashing. Never use this branch as
a public or general release without successful device testing.
