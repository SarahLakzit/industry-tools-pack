# Industry Tools Pack — one testbench, many simulators, real waveforms

**Project 14 in my AI-chip portfolio.**

Commercial chip teams run Synopsys VCS / Siemens Questa and debug in
Verdi. Licenses cost more than a car — but the *portability skills* are
free to prove. This project does exactly that with the 4×4 systolic INT8
engine from my [mini-npu](https://github.com/SarahLakzit/mini-npu) family:

1. **One testbench that runs identically everywhere** — `tb/tb_portable.sv`
   obeys the industry-portable subset: no file I/O (vectors embedded), no
   `$urandom` (a hand-written LFSR gives bit-identical "random" data on
   every simulator), a self-contained golden model, and a single
   machine-checkable verdict line.
2. **Proven on four simulator setups** — local Verilator 5.054, local
   Icarus Verilog 13.0, **and both again on EDA Playground's cloud**
   (Icarus 12.0, Verilator 5.044) produce the identical verdict:
   `PORTABLE_TB_RESULT: PASS (64 checks)`. Cloud logs:
   `waveforms/edaplayground_icarus.log`, `waveforms/edaplayground_verilator.log`.
3. **Real waveform debugging evidence** — a VCD capture of the actual run
   (`waveforms/mini_npu_stream.vcd`), viewable in GTKWave/Surfer (the free
   Verdi equivalents), plus a rendered timing diagram
   (`waveforms/mini_npu_stream.png`) showing the four transaction phases.
4. **Commercial simulators honestly out of reach** — EDA Playground's
   VCS/Questa/Xcelium require a company/university email (Gmail is
   explicitly refused), so no VCS run is claimed. The same sources run
   there in ~2 minutes from any validated work/school account. See
   [docs/industry_tools.md](docs/industry_tools.md).

**10/10 automated tests pass** (`make test`).

## Why one testbench on two simulators is real evidence

A testbench that only runs on one simulator proves nothing about
portability — every simulator accepts different SystemVerilog subsets.
Writing stimulus that is **bit-identical across simulators** (deterministic
LFSR instead of `$urandom`, embedded vectors instead of `$readmemh`,
explicit golden model instead of tool-specific tricks) is the actual
industry skill, and the two-simulator identical verdict is the proof.

## The waveform story

![timing diagram](waveforms/mini_npu_stream.png)

Four transactions (identity, zeros, INT8-extremes, LFSR-random), each with
its reset + streaming window, captured from the Icarus run as VCD and
rendered by `waveforms/render_waveform.py`. Open the `.vcd` in Surfer
(`brew install surfer`) or GTKWave to inspect any of the 16 accumulators
and the skewed A/B inputs interactively — the same workflow as Verdi's
`fsdb`, in an open format.

## Reproduce

macOS: `brew install verilator icarus-verilog surfer` · Python 3.10+.

```bash
make test       # 10 checks: both simulators, identical verdicts, VCD, PNG
make verilator  # run on Verilator only
make icarus     # run on Icarus only
make wave       # regenerate the VCD capture + rendered PNG
```

## Repository layout

```
rtl/                        the DUT (4x4 systolic array, INT8)
tb/tb_portable.sv           the simulator-neutral testbench (the point)
verification/test_p14.py    10 automated tests
waveforms/mini_npu_stream.vcd   real capture from the Icarus run
waveforms/mini_npu_stream.png   rendered timing diagram (evidence)
waveforms/render_waveform.py    VCD parser + renderer
docs/industry_tools.md      tool mapping, EDA Playground status + procedure
```

## Honest limitations

- **No VCS run is claimed.** EDA Playground's commercial simulators
  require a validated account with a company/institution email — the
  site explicitly refuses free addresses like Gmail, and faking an
  affiliation would break its terms. The claim is *identical verdicts on
  four free simulator setups* (two local, two on EDA Playground's
  cloud), logs included.
- Verdi/GTKWave skills are demonstrated via the open VCD flow; Verdi
  itself (FSDB, assertions GUI) needs a Synopsys license.
- The DUT is small by design — portability discipline matters more than
  design size.

## Family

[uvm-verification-lab](https://github.com/SarahLakzit/uvm-verification-lab) ·
[mini-npu](https://github.com/SarahLakzit/mini-npu) ·
[npu-generator](https://github.com/SarahLakzit/npu-generator) ·
[mini-npu-soc](https://github.com/SarahLakzit/mini-npu-soc)

## License

MIT
