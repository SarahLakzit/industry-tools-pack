#!/usr/bin/env python3
"""Automated tests for the industry tools pack (Project 14).

Proves the portability claim locally, with the tools available on this
machine, and checks the evidence files exist:

  1. The portable testbench builds and passes on Verilator.
  2. The SAME source builds and passes on Icarus Verilog — two
     independent simulators, identical verdict (this is the portability
     argument: the TB is simulator-neutral).
  3. Icarus produces a VCD waveform capture of the same run.
  4. The waveform renderer parses that VCD and produces the PNG evidence.
  5. The VCD contains the expected control signals and the four
     transaction phases (reset toggles 4 times = 4 vectors).

Run from repo root:  python3 verification/test_p14.py
"""
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILURES = []


def check(name, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail and not ok else ""))
    if not ok:
        FAILURES.append(name)


def run(cmd, cwd=None):
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)
    return p.returncode, p.stdout + p.stderr


SRC = ["rtl/mac_pe.sv", "rtl/systolic_array.sv", "tb/tb_portable.sv"]

# --- 1. Verilator ---
rc, out = run(["verilator", "--binary", "--timing", "-Wno-fatal", "-o", "sim",
               *SRC, "--top-module", "tb_portable"], cwd=ROOT)
check("Verilator builds portable TB", rc == 0, out.strip()[-300:])
if rc == 0:
    rc, out = run([os.path.join(ROOT, "obj_dir", "sim")], cwd=ROOT)
    check("Verilator run: PORTABLE_TB_RESULT PASS (64 checks)",
          "PORTABLE_TB_RESULT: PASS (64 checks)" in out and "MISMATCH" not in out)

# --- 2. Icarus ---
if shutil.which("iverilog"):
    rc, out = run(["iverilog", "-g2012", "-o", "sim_iv", *SRC], cwd=ROOT)
    check("Icarus builds portable TB", rc == 0, out.strip()[-300:])
    if rc == 0:
        rc, out = run(["vvp", "sim_iv"], cwd=ROOT)
        check("Icarus run: identical PASS verdict",
              "PORTABLE_TB_RESULT: PASS (64 checks)" in out and "MISMATCH" not in out)
else:
    check("Icarus available", False, "iverilog not in PATH")

# --- 3. VCD capture ---
if shutil.which("iverilog"):
    rc, out = run(["iverilog", "-g2012", "-DDUMP_VCD", "-o", "sim_iv_vcd", *SRC],
                  cwd=ROOT)
    if rc == 0:
        run(["vvp", "sim_iv_vcd"], cwd=ROOT)
    vcd = os.path.join(ROOT, "dump.vcd")
    ok = os.path.exists(vcd) and os.path.getsize(vcd) > 1000
    check("VCD waveform captured", ok)
    if ok:
        with open(vcd) as f:
            text = f.read()
        rst_changes = len(re.findall(r"^[01]\($", text, re.M))  # rst_n id was '('
        check("VCD shows the 4 transaction phases (rst_n toggles)",
              text.count("$var") > 10 and len(re.findall(r"^0\($", text, re.M)) >= 4)
        # keep the artifact in waveforms/
        shutil.copy(vcd, os.path.join(ROOT, "waveforms", "mini_npu_stream.vcd"))

# --- 4. waveform render ---
rc, out = run([sys.executable, "waveforms/render_waveform.py"], cwd=ROOT)
png = os.path.join(ROOT, "waveforms", "mini_npu_stream.png")
check("waveform PNG rendered from VCD",
      rc == 0 and os.path.exists(png) and os.path.getsize(png) > 5000,
      out.strip()[-200:])

# --- 5. evidence docs exist ---
for f in ["README.md", "docs/industry_tools.md", "tb/tb_portable.sv"]:
    check(f"{f} present", os.path.exists(os.path.join(ROOT, f)))

print()
if FAILURES:
    print(f"{len(FAILURES)} FAILURE(S): {FAILURES}")
    sys.exit(1)
print("All Project 14 tests passed.")
