#!/usr/bin/env python3
"""Compare old donor ODM/DLKM against the verified 11.5.6 stock partitions."""
import argparse
import hashlib
import json
import os
import shutil
import stat
import subprocess
import tempfile
from pathlib import Path

NEW = {
    "odm": "42487ae5fc34c1696a137e3d5f79429d86b9ddb98eea423737a1efe0880eafae",
    "vendor_dlkm": "c5b26f83cbd085ad8a8e6afe0f117f281ffffcbdd91f1d04ac7294aa923d7325",
    "system_dlkm": "f446e38fca2ba75017c67cc86509b319a73d0b45db5e567dd6244187ac699a1c",
}
OLD_SUPER_MD5 = "233a4dffb805e6d0100032f021d80d78"

def digest(p, algorithm="sha256"):
    h=hashlib.new(algorithm)
    with p.open("rb") as f:
        for block in iter(lambda:f.read(4*1024*1024),b""):
            h.update(block)
    return h.hexdigest()

def run(*args):
    subprocess.run([str(x) for x in args],check=True)

def scan(root):
    result={}
    for base, dirs, files in os.walk(root,followlinks=False):
        for name in sorted(dirs+files):
            p=Path(base)/name
            rel=p.relative_to(root).as_posix()
            st=p.lstat()
            if stat.S_ISLNK(st.st_mode):
                result[rel]=("link",os.readlink(p))
            elif stat.S_ISREG(st.st_mode):
                result[rel]=("file",digest(p))
    return result

def module_info(root, rel):
    modinfo=shutil.which("modinfo")
    if not modinfo:
        return "modinfo unavailable"
    p=root/rel
    if not p.is_file() or p.is_symlink():
        return "-"
    values={}
    for field in ("vermagic","srcversion","depends"):
        r=subprocess.run([modinfo,"-F",field,str(p)],text=True,capture_output=True)
        values[field]=r.stdout.strip() if r.returncode==0 else "UNREADABLE"
    return json.dumps(values,sort_keys=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--old-super",type=Path,required=True)
    p.add_argument("--new-images",type=Path,required=True)
    p.add_argument("--bin",type=Path,required=True)
    p.add_argument("--work",type=Path,required=True,help="Audit scratch parent; needs space for the expanded old super")
    a=p.parse_args()
    old=a.old_super.resolve()
    if digest(old,"md5")!=OLD_SUPER_MD5:
        raise SystemExit("STOP: old super is not the pinned RR donor")
    for part,expected in NEW.items():
        if digest(a.new_images/(part+"_a.img"))!=expected:
            raise SystemExit("STOP: new image SHA mismatch: "+part)
    a.work.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="nx809j-companions-",dir=a.work) as tmp:
        t=Path(tmp)
        with old.open("rb") as f:
            sparse=f.read(4)==bytes.fromhex("3aff26ed")
        raw=t/"super.raw.img" if sparse else old
        if sparse:
            run(a.bin/"simg2img",old,raw)
        for part in NEW:
            print("===== "+part+" =====",flush=True)
            run(a.bin/"lpunpack","-p",part+"_a",raw,t)
            oldimg=t/(part+"_a.img")
            newimg=a.new_images/(part+"_a.img")
            print("Old SHA256",digest(oldimg),"New SHA256",digest(newimg),flush=True)
            oldroot,newroot=t/"old",t/"new"
            run(a.bin/"fsck.erofs","--extract="+str(oldroot),oldimg)
            run(a.bin/"fsck.erofs","--extract="+str(newroot),newimg)
            b,c=scan(oldroot),scan(newroot)
            count=0
            for rel in sorted(b.keys()|c.keys()):
                if b.get(rel)==c.get(rel): continue
                count+=1
                state="ADDED" if rel not in b else "REMOVED" if rel not in c else "MODIFIED"
                print(state,rel,sep="\t")
                if rel.endswith((".ko",".ko.gz",".ko.xz",".ko.zst")):
                    print("OLD",module_info(oldroot,rel),"NEW",module_info(newroot,rel))
            print("Changed content/link paths:",count,flush=True)
            if part.endswith("dlkm"):
                for label,root,entries in (("OLD",oldroot,b),("NEW",newroot,c)):
                    values={module_info(root,r) for r in entries if r.endswith((".ko",".ko.gz",".ko.xz",".ko.zst"))}
                    print(label,"module metadata (unique):")
                    for value in sorted(values): print(value)
            shutil.rmtree(oldroot)
            shutil.rmtree(newroot)
            oldimg.unlink()
    print("Read-only input audit complete. Results do not establish kernel ABI or runtime compatibility.")

if __name__=="__main__":
    main()
