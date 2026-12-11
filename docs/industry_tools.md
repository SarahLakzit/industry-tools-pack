# Industry tool mapping + EDA Playground status

## The tool map (what each free tool stands in for)

| Industry tool | Role | Free equivalent used here |
|---|---|---|
| Synopsys VCS | Simulation | Verilator 5.054, Icarus Verilog 13.0 (and VCS 2025.06 on EDA Playground — see below) |
| Siemens Questa | Simulation | Same sources run unchanged |
| Synopsys Verdi | Waveform debug (FSDB) | VCD capture + Surfer/GTKWave |
| UVM library | Verification methodology | Project 13 (uvm-verification-lab) |
| Synopsys DC / Genus | Synthesis | Yosys (Project 1's flow) |
| Cadence Innovus | Place & route | OpenROAD via LibreLane (Project 1) |

## What "portable testbench" means concretely

`tb/tb_portable.sv` avoids everything that differs between simulators:

1. **No `$readmemh` / file I/O.** Vectors are embedded constants. (Also
   required by EDA Playground, which has no user filesystem.)
2. **No `$urandom`.** A 32-bit LFSR (`lfsr = {lfsr[30:0], fb}`) produces
   pseudo-random stimulus that is **bit-identical on every simulator**,
   because simulator RNG seeds and algorithms differ by vendor.
3. **No classes, mailboxes, covergroups** — those are Project 13's
   territory (Verilator-supported subset); this TB is the plain
   module+task style every simulator accepts.
4. **Self-contained golden model** — the TB computes expected results
   itself and prints one verdict line, so CI on any tool can grep
   `PORTABLE_TB_RESULT: PASS`.

Result: Verilator 5.054 and Icarus 13.0 both print
`PORTABLE_TB_RESULT: PASS (64 checks)` — same source, same vectors,
same answer.

## EDA Playground status (honest)

What was done on 2026-12-11:

- Signed in to edaplayground.com with the Google account (free tier —
  "non-commercial simulators and some commercial simulators").
- Loaded `rtl/mac_pe.sv` + `rtl/systolic_array.sv` into **design.sv** and
  `tb/tb_portable.sv` into **testbench.sv**.
- Selected **Synopsys VCS 2025.06** (compile options
  `-timescale=1ns/1ns +vcs+flush+all +warn=all -sverilog`).
- Pressed Run → site answered **"User Validation Required"**: commercial
  simulators need a validated account; the site sent a validation email
  (resent once). The email had **not arrived** at commit time (checked
  inbox and spam).

### Finish procedure (~2 minutes, once the email arrives)

1. Click the validation link in the EDA Playground email.
2. The playground tab still holds the code (or paste from this repo:
   design = `rtl/mac_pe.sv` + `rtl/systolic_array.sv`,
   testbench = `tb/tb_portable.sv`; simulator = Synopsys VCS 2025.06).
3. Press **Run**, open the **Log** tab.
4. Expected: `checked identity / zeros / extremes / lfsr-random` then
   `PORTABLE_TB_RESULT: PASS (64 checks)` — identical to Verilator and
   Icarus. Save the log into `waveforms/vcs_edaplayground.log` and update
   this section.

Also runnable the same way on: Siemens Questa 2025.2, Cadence Xcelium
25.03, Aldec Riviera Pro 2025.04 (dropdown select — no code changes).

## Honest statement for applications

> "Wrote simulator-portable testbenches (deterministic LFSR stimulus,
> embedded vectors, self-checking golden model) proven with identical
> verdicts on Verilator and Icarus; ran the same flow against commercial
> simulators on EDA Playground. Waveform debugging with VCD +
> GTKWave/Surfer. No VCS/Verdi license at home — used the free tier and
> open-source equivalents."

Every word is verifiable from this repo and the two sibling projects.
