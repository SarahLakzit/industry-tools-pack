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

## EDA Playground status (honest, final)

What was done on 2026-12-11:

- Signed in to edaplayground.com with the Google account (free tier).
- Loaded `rtl/mac_pe.sv` + `rtl/systolic_array.sv` into **design.sv** and
  `tb/tb_portable.sv` into **testbench.sv**.
- **Ran on the site's cloud Icarus Verilog 12.0** →
  `PORTABLE_TB_RESULT: PASS (64 checks)` — log:
  `waveforms/edaplayground_icarus.log`.
- **Ran on the site's cloud Verilator v5.044** →
  `PORTABLE_TB_RESULT: PASS (64 checks)` — log:
  `waveforms/edaplayground_verilator.log`.

So the identical verdict now holds on **four simulator setups**: local
Verilator 5.054, local Icarus 13.0, Doulos-cloud Icarus 12.0, and
Doulos-cloud Verilator 5.044.

### Why there is no VCS run (and won't be, from a personal account)

Commercial simulators on EDA Playground (VCS, Questa, Xcelium, Riviera)
require a **validated account**, and the site's validation form states
explicitly: *"please supply your company or institution email address.
Access will not be granted to freely available email addresses (eg
gmail)."* The form also demands current company/institution affiliation
details under limited-use terms. With only a personal Gmail address,
validation is impossible without fabricating an affiliation — which
would violate the site's terms, so it was not done. The exact same
sources remain runnable there in ~2 minutes from any validated company
or university account: paste design + testbench, pick the simulator,
press Run, expect `PORTABLE_TB_RESULT: PASS (64 checks)`.

## Honest statement for applications

> "Wrote simulator-portable testbenches (deterministic LFSR stimulus,
> embedded vectors, self-checking golden model) proven with identical
> verdicts on four simulator setups — local Verilator, local Icarus, and
> both on EDA Playground's cloud. Waveform debugging with VCD +
> GTKWave/Surfer. No VCS/Verdi license at home — commercial cloud
> simulators require a company/university email, so I used open-source
> equivalents and the free tier."

Every word is verifiable from this repo and the two sibling projects.
