// tb_portable.sv — one testbench that runs IDENTICALLY on:
//   Synopsys VCS, Siemens Questa, Cadence Xcelium, Icarus, Verilator.
//
// Portability rules honored (this is the industry-portable subset):
//   * no $readmemh / file I/O — vectors are embedded constants
//     (EDA Playground has no filesystem for user files)
//   * no $urandom — a hand-written LFSR gives the same "random" data on
//     every simulator, bit for bit
//   * no classes, no mailboxes, no covergroups — plain module + tasks
//   * golden reference computed in the testbench itself, exact compare
//
// Prints a single machine-checkable verdict line:
//   PORTABLE_TB_RESULT: PASS (N checks)   or   FAIL (M mismatches)
`timescale 1ns/1ps

module tb_portable;
  localparam int R = 4;
  localparam int C = 4;
  localparam int KMAX = 16;
  localparam int T = KMAX + R + C;

  reg clk = 0;
  reg rst_n = 0;
  reg en = 0;
  reg signed [7:0] a_in [0:R-1];
  reg signed [7:0] b_in [0:C-1];
  wire signed [31:0] acc_flat [0:R*C-1];

  systolic_array dut (
    .clk(clk), .rst_n(rst_n), .en(en),
    .a_in(a_in), .b_in(b_in), .acc_flat(acc_flat)
  );

  always #5 clk = ~clk;

  // ---------------- current vector under test ----------------
  reg signed [7:0] A [0:R-1][0:KMAX-1];
  reg signed [7:0] B [0:KMAX-1][0:C-1];
  integer n_checks = 0;
  integer n_errors = 0;

  // 32-bit LFSR: deterministic "random" data, same on every simulator
  reg [31:0] lfsr;
  function automatic [7:0] next_byte;
    input dummy;  // some tools dislike zero-arg functions
    reg fb;
    begin
      fb = lfsr[31] ^ lfsr[21] ^ lfsr[1] ^ lfsr[0];
      lfsr = {lfsr[30:0], fb};
      next_byte = lfsr[7:0];
    end
  endfunction

  task automatic clear_mats;
    integer i, k, j;
    begin
      for (i = 0; i < R; i = i + 1)
        for (k = 0; k < KMAX; k = k + 1) A[i][k] = 0;
      for (k = 0; k < KMAX; k = k + 1)
        for (j = 0; j < C; j = j + 1) B[k][j] = 0;
    end
  endtask

  // Stream the current A/B through the DUT with the skew contract,
  // then compare every accumulator against the in-TB golden model.
  task automatic run_and_check(input [127:0] vname);
    integer cyc, i, j, k, got, want;
    begin
      @(negedge clk);
      rst_n = 0; en = 0;
      for (i = 0; i < R; i = i + 1) a_in[i] = 0;
      for (j = 0; j < C; j = j + 1) b_in[j] = 0;
      repeat (2) @(negedge clk);
      rst_n = 1;
      for (cyc = 0; cyc < T; cyc = cyc + 1) begin
        en = 1;
        for (i = 0; i < R; i = i + 1) begin
          k = cyc - i;  // row skew
          a_in[i] = (k >= 0 && k < KMAX) ? A[i][k] : 8'sd0;
        end
        for (j = 0; j < C; j = j + 1) begin
          k = cyc - j;  // column skew
          b_in[j] = (k >= 0 && k < KMAX) ? B[k][j] : 8'sd0;
        end
        @(negedge clk);
      end
      en = 0;
      repeat (2) @(negedge clk);
      for (i = 0; i < R; i = i + 1) begin
        for (j = 0; j < C; j = j + 1) begin
          want = 0;
          for (k = 0; k < KMAX; k = k + 1)
            want = want + A[i][k] * B[k][j];
          got = acc_flat[i*C+j];
          n_checks = n_checks + 1;
          if (got !== want) begin
            n_errors = n_errors + 1;
            $display("MISMATCH %0s acc[%0d][%0d]: got %0d want %0d",
                     vname, i, j, got, want);
          end
        end
      end
      $display("checked %0s", vname);
    end
  endtask

  integer i, k, j;
  initial begin
`ifdef DUMP_VCD
    $dumpfile("dump.vcd");
    $dumpvars(0, tb_portable);
`endif

    // ---- vector 1: identity x sequential -----------------------------
    clear_mats();
    for (i = 0; i < R; i = i + 1) A[i][i] = 1;
    for (k = 0; k < KMAX; k = k + 1)
      for (j = 0; j < C; j = j + 1) B[k][j] = (k * C + j) % 100 + 1;
    run_and_check("identity");

    // ---- vector 2: all zeros -----------------------------------------
    clear_mats();
    run_and_check("zeros");

    // ---- vector 3: INT8 extremes (worst-case accumulation) -----------
    clear_mats();
    for (i = 0; i < R; i = i + 1)
      for (k = 0; k < KMAX; k = k + 1) A[i][k] = -128;
    for (k = 0; k < KMAX; k = k + 1)
      for (j = 0; j < C; j = j + 1) B[k][j] = -128;
    run_and_check("extremes");

    // ---- vector 4: LFSR pseudo-random (same bits on every simulator) -
    clear_mats();
    lfsr = 32'hDEAD_BEEF;
    for (i = 0; i < R; i = i + 1)
      for (k = 0; k < KMAX; k = k + 1) A[i][k] = next_byte(0);
    for (k = 0; k < KMAX; k = k + 1)
      for (j = 0; j < C; j = j + 1) B[k][j] = next_byte(0);
    run_and_check("lfsr-random");

    // ---- verdict ------------------------------------------------------
    if (n_errors == 0)
      $display("PORTABLE_TB_RESULT: PASS (%0d checks)", n_checks);
    else
      $display("PORTABLE_TB_RESULT: FAIL (%0d mismatches)", n_errors);
    $finish;
  end
endmodule
