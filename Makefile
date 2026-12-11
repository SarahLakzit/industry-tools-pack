test:
	python3 verification/test_p14.py

verilator:
	verilator --binary --timing -Wno-fatal -o sim \
	  rtl/mac_pe.sv rtl/systolic_array.sv tb/tb_portable.sv \
	  --top-module tb_portable
	./obj_dir/sim

icarus:
	iverilog -g2012 -o sim_iv rtl/mac_pe.sv rtl/systolic_array.sv tb/tb_portable.sv
	vvp sim_iv

wave:
	iverilog -g2012 -DDUMP_VCD -o sim_iv_vcd rtl/mac_pe.sv rtl/systolic_array.sv tb/tb_portable.sv
	vvp sim_iv_vcd
	cp dump.vcd waveforms/mini_npu_stream.vcd
	python3 waveforms/render_waveform.py

lint:
	verilator --lint-only -Wno-fatal rtl/mac_pe.sv rtl/systolic_array.sv

clean:
	rm -rf obj_dir sim_iv sim_iv_vcd dump.vcd

.PHONY: test verilator icarus wave lint clean
