"""Prefix-sliced ?d x9 sweep (100 slices of 10^7, resumable).
Usage: sweep6.py [start] [end]  (two-digit prefixes, end exclusive)
"""
import os
import subprocess
import sys

WORK = "/kaggle/working"
HOME = os.path.join(WORK, "wtv2")
TGT = os.path.join(WORK, "tgt.bin")
OUT = os.path.join(WORK, "found.txt")
POT = os.path.join(WORK, "knob.pot")


def sh(cmd, tail=400):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if r.stdout:
        print(r.stdout[-tail:], flush=True)
    if r.stderr:
        print(r.stderr[-tail:], flush=True)
    print("rc=" + str(r.returncode), flush=True)
    return r.returncode


start = 50
end = 100
for ab in range(start, end):
    mask = "%02d?d?d?d?d?d?d?d" % ab
    print("== slice " + str(ab) + " ==", flush=True)
    rc = sh("cd " + HOME + " && ./wtsweep -m 22000 -a 3 " + TGT + " '" + mask + "' -o " + OUT
            + " --potfile-path " + POT + " -w 1 --force --quiet")
    if os.path.isfile(OUT) and os.path.getsize(OUT) > 0:
        print("HIT slice=" + str(ab), flush=True)
        sh("cat " + OUT)
        print("DONE-HIT", flush=True)
        sys.exit(0)
    print("slice " + str(ab) + " exhausted", flush=True)
print("DONE-COMPLETE no-converge", flush=True)
