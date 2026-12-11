#!/usr/bin/env python3
"""Render the captured VCD into a PNG timing diagram (stdlib + a tiny VCD
parser — no external packages beyond matplotlib for drawing).

The picture is the evidence that the systolic skew works: A rows arrive
staggered by row, B columns staggered by column, and the accumulators
settle to their final values after K+R+C streamed cycles.

Run:  python3 waveforms/render_waveform.py
Reads: waveforms/mini_npu_stream.vcd
Writes: waveforms/mini_npu_stream.png
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
VCD = os.path.join(HERE, "mini_npu_stream.vcd")
PNG = os.path.join(HERE, "mini_npu_stream.png")

WANTED_NAMES = ["clk", "en", "rst_n"]


def parse_vcd(path):
    """Minimal VCD parser: returns (timescale, {name: [(time, value), ...]}).
    Handles scalar and vector signals; enough for this project's dumps."""
    with open(path) as f:
        text = f.read()
    header, _, body = text.partition("$enddefinitions")
    id2name = {}
    for line in header.splitlines():
        parts = line.split()
        if len(parts) >= 5 and parts[0] == "$var":
            # $var wire 8 ! a_in[0] [7:0] $end  (name may include range)
            name = parts[4]
            if name not in id2name.values():
                id2name[parts[3]] = name
    signals = {}
    t = 0
    for line in body.splitlines():
        line = line.strip()
        if not line or line.startswith("$") or line.startswith("#") is False and not line:
            pass
        if line.startswith("#"):
            t = int(line[1:])
        elif line[0] in "01xzXZ":
            # scalar: <value><id>
            val, ident = line[0], line[1:]
            if ident in id2name:
                signals.setdefault(id2name[ident], []).append((t, int(val == "1")))
        elif line[0] in "bB":
            # vector: b<bits> <id>
            bits, ident = line[1:].split()
            if ident in id2name:
                try:
                    v = int(bits.replace("x", "0").replace("z", "0"), 2)
                except ValueError:
                    continue
                signals.setdefault(id2name[ident], []).append((t, v))
    return signals


def main():
    signals = parse_vcd(VCD)
    print(f"parsed {len(signals)} signals from {os.path.basename(VCD)}")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # pick a small, readable set: control + one A input + one B input +
    # two accumulators (whatever names the dump carries)
    def pick(pred):
        for name in signals:
            if pred(name):
                return name
        return None

    show = []
    for n in ["clk", "rst_n", "en"]:
        if n in signals:
            show.append(n)
    a0 = pick(lambda n: "a_in" in n and ("[0]" in n or n.endswith("0")))
    b0 = pick(lambda n: "b_in" in n and ("[0]" in n or n.endswith("0")))
    acc0 = pick(lambda n: "acc" in n and ("[0]" in n))
    acc5 = pick(lambda n: "acc" in n and ("[5]" in n))
    for n in [a0, b0, acc0, acc5]:
        if n and n not in show:
            show.append(n)

    fig, axes = plt.subplots(len(show), 1, figsize=(11, 1.2 * len(show) + 1),
                             sharex=True)
    if len(show) == 1:
        axes = [axes]
    for ax, name in zip(axes, show):
        tv = signals[name]
        ts = [t for t, _ in tv] + [tv[-1][0] + 10]
        vs = [v for _, v in tv] + [tv[-1][1]]
        if max(vs) <= 1:
            ax.step(ts, vs, where="post", color="#0f4c81", lw=1.4)
            ax.set_ylim(-0.2, 1.2)
        else:
            ax.step(ts, vs, where="post", color="#0f4c81", lw=1.4)
        ax.set_ylabel(name, fontsize=8, rotation=0, ha="right", va="center")
        ax.tick_params(labelsize=7)
        ax.grid(alpha=0.25)
    axes[-1].set_xlabel("time (ns)", fontsize=9)
    fig.suptitle("Mini-NPU stream capture (VCD → this plot)\n"
                 "skewed A/B inputs, accumulators settling after K+R+C cycles",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(PNG, dpi=150)
    print(f"wrote {PNG}")


if __name__ == "__main__":
    main()
