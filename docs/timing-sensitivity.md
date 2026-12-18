# Static Timing Analysis and Automated Timing Constraint Sensitivity Analysis

I used a fixed 59-cell netlist of a 4-bit, two-stage design. Logic ahead of the first register computes add, XOR, AND, or OR from `A` and `B`, selected by `S`. The registered select controls increment, decrement, XOR with a constant, or rotate between stages. An increment by three drives output `Y` from the second stage. This structure provides distinct input-to-register, register-to-register, and register-to-output paths.

## Analysis setup

Tempus 23.18 used the 45 nm HVT library, an ideal clock, and SI off, with no extracted parasitics. The baseline timing check reported one ideal-clock waveform warning and 11 missing input-drive assertions. The sweeps use late analysis. The minimum-delay constraints below were held fixed.

| Baseline constraint | Value |
| --- | ---: |
| Clock period | 1.00 ns |
| Input delay, maximum / minimum | 0.20 / 0.05 ns |
| Output delay, maximum / minimum | 0.30 / −0.05 ns |

## Constraint sensitivity

For each scenario I examined Path 1 from the relevant late-timing path group. With slack equal to required time minus arrival time, each sweep moved one side of that equation. Both the startpoint and endpoint remained constant within each five-point group.

| Sweep | Worst path | Observed response | Slack, first → last |
| --- | --- | --- | ---: |
| Clock period, 2.00 → 0.60 ns | `data_r_reg[0]/CK` → `result_r_reg[3]/D` | Required time fell by 1.400 ns. Arrival stayed at 0.253 ns. | 1.715 → 0.315 ns |
| Maximum input delay, 0.05 → 0.40 ns | `B[0]` → `data_r_reg[3]/D` | Arrival rose by 0.350 ns. Required time stayed at 0.969 ns. | 0.720 → 0.370 ns |
| Maximum output delay, 0.10 → 0.50 ns | `result_r_reg[1]/CK` → `Y[3]` | Required time fell by 0.400 ns. Arrival stayed at 0.161 ns. | 0.739 → 0.339 ns |

The register-to-register path used 68 ps of clock-to-Q, 185 ps of logic delay, and 32 ps of setup time. The input-to-register path had 198 ps of internal logic delay. The register-to-output path used 63 ps of clock-to-Q and 98 ps of logic delay. Tempus rounds the displayed arrival, required time, and slack independently, which explains the 1 ps difference when subtracting the displayed input-path values. [All 15 measured cases](../data/timing-sensitivity.csv)

Linear extrapolation gives zero slack near a 0.285 ns clock for the register-to-register group, a 0.770 ns maximum input delay, and a 0.839 ns maximum output delay, with the other constraints fixed at their respective baseline values. All three thresholds lie outside the sampled ranges.

### Baseline timing reports

![Tempus register-to-register path at a 1.00 ns clock period, with 0.715 ns of setup slack.](../figures/timing/tempus-register-to-register-path.png)

[Input-to-register path at 0.20 ns maximum input delay](../figures/timing/tempus-input-to-register-path.png) · [Register-to-output path at 0.30 ns maximum output delay](../figures/timing/tempus-register-to-output-path.png)

## Automated sweep

The workflow generates and verifies 15 SDC files, with each case allowed to change only its designated constraint. It starts a separate Tempus process for each case using the same netlist and library, then exports Path 1 endpoints, arrival time, required time, slack, and status. The parser checks the reported units, slack arithmetic, and status before writing the combined CSV.

[Constraint validation output](../figures/timing/sta-constraint-validation.png) · [Batch timing results](../figures/timing/sta-batch-timing-results.png)

Run with Python 3.8 or later, Cadence Tempus Stylus, an authorized HVT Liberty file, and the fixed mapped netlist for the `sequential_timing` top module. Run from the repository root and choose a new output directory for each invocation.

```sh
python3 sta/sweep.py run \
  --library /path/to/fast_vdd1v0_basicCells_hvt.lib \
  --netlist /path/to/sequential_timing_netlist.sv \
  --output build/timing-sweep
```

Use `python3 sta/sweep.py prepare --output build/constraints-check` to generate and validate the SDC files without Tempus. The batch writes individual timing reports, timing-check summaries, and transcripts alongside `results.csv`.

[Baseline SDC](../sta/baseline.sdc) · [Batch driver](../sta/sweep.py) · [Tempus driver](../sta/run_timing.tcl)
