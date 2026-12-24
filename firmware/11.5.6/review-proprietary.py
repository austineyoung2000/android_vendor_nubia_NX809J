#!/usr/bin/env python3
"""Prepare a read-only source-blob review from the two verified NX809J vendor images."""
import argparse
import hashlib
import json
import shutil
import stat
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent

def digest(p, algorithm="sha256"):
    h = hashlib.new(algorithm)
    with p.open("rb") as f:
        for block in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def check_image(p, info):
    if not p.is_file() or p.stat().st_size != info["size"] or digest(p) != info["sha256"]:
        raise SystemExit("STOP: unexpected vendor image: " + str(p))

def run(*args):
    return subprocess.run([str(x) for x in args], check=True)

def safe_file(root, rel):
    p = root / rel
    if p.is_symlink() or not p.is_file() or p.resolve() != p.absolute():
        return None
    return p

def dynamic(p):
    with p.open("rb") as f:
        if f.read(4) != b"\x7fELF":
            return None
    output = subprocess.check_output(["readelf", "-dW", str(p)], text=True)
    return sorted(line.split("[", 1)[1].split("]", 1)[0]
                  for line in output.splitlines() if ("(NEEDED)" in line or "(SONAME)" in line) and "[" in line)

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--old-image", type=Path, required=True)
    ap.add_argument("--new-image", type=Path, required=True)
    ap.add_argument("--vendor-repo", type=Path, required=True)
    ap.add_argument("--bin", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True, help="New directory outside the vendor checkout")
    ap.add_argument("--export-candidates", action="store_true", help="Copy exact stock-matching candidates to separate review directory, never to Git")
    a = ap.parse_args()
    old, new, repo, out = a.old_image.resolve(), a.new_image.resolve(), a.vendor_repo.resolve(), a.output.absolute()
    if out.exists() or out.is_symlink() or out.resolve().is_relative_to(repo):
        raise SystemExit("STOP: choose a new output directory outside the repository")
    contract = json.loads((HERE / "vendor-delta.json").read_text())
    check_image(old, contract["source"])
    check_image(new, contract["target_vendor"])
    if subprocess.check_output(["git","-C",str(repo),"status","--porcelain","--untracked-files=no"]).strip():
        raise SystemExit("STOP: vendor checkout has tracked changes")
    pins = set(json.loads((repo / "native-display-v5.json").read_text())["files"])
    tracked = {p.decode() for p in subprocess.check_output(
        ["git","-C",str(repo),"ls-files","-z","--","proprietary/vendor/"]).split(b"\0") if p}
    out.mkdir(parents=True)
    counts = {}
    report = []
    with tempfile.TemporaryDirectory(prefix="nx809j-blob-review-", dir=out) as tmp:
        tmp = Path(tmp)
        oldroot, newroot = tmp/"old", tmp/"new"
        for image, root in [(old,oldroot),(new,newroot)]:
            run(a.bin/"fsck.erofs", "--extract="+str(root), image)
        for line in (HERE/"vendor-path-changes.tsv").read_text().splitlines()[1:]:
            status, rel = line.split("\t",1)
            if Path(rel).is_absolute() or ".." in Path(rel).parts:
                raise SystemExit("Unexpected inventory path")
            dest = "proprietary/vendor/" + rel
            previous = safe_file(oldroot,rel)
            current = safe_file(newroot,rel)
            source = safe_file(repo,dest)
            before = digest(previous) if previous else ""
            after = digest(current) if current else ""
            source_hash = digest(source) if source else ""
            if rel in pins:
                reason = "KEEP_PINNED_V5"
            elif dest not in tracked:
                reason = "REVIEW_UNTRACKED_PATH"
            elif status != "MODIFIED" or not (previous and current and source):
                reason = "REVIEW_ADDITION_REMOVAL_OR_LINK"
            elif before != source_hash:
                reason = "REVIEW_CUSTOM_FIXUP_OR_LFS"
            elif rel.startswith(("firmware/","etc/selinux/","etc/init/","etc/vintf/","etc/display","lib/modules/")) or rel.endswith(".ko") or rel == "build.prop":
                reason = "REVIEW_RUNTIME_POLICY_OR_FIRMWARE"
            else:
                try:
                    reason = "CANDIDATE" if dynamic(previous) == dynamic(current) else "REVIEW_ELF_DEPENDENCIES"
                except (OSError, subprocess.CalledProcessError, IndexError):
                    reason = "REVIEW_ELF_TOOL_FAILURE"
            if reason == "CANDIDATE" and a.export_candidates:
                target = out/"candidate"/dest
                target.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(current,target)
                target.chmod(stat.S_IMODE(source.stat().st_mode))
                if digest(target) != after:
                    raise SystemExit("Candidate copy mismatch: "+rel)
            report.append((status, reason, rel, before, after, source_hash))
            counts[reason] = counts.get(reason,0)+1
    with (out/"review.tsv").open("w") as f:
        f.write("stock_change\treview_status\tpath\told_sha256\tnew_sha256\trepo_sha256\n")
        for row in report:
            f.write("\t".join(row)+"\n")
    (out/"summary.json").write_text(json.dumps(counts,indent=2,sort_keys=True)+"\n")
    print(json.dumps(counts,indent=2,sort_keys=True))
    print("Review only:",out,"— no source checkout, Git ref, or firmware image changed.")

if __name__ == "__main__":
    main()
