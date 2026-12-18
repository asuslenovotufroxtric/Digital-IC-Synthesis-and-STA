# RTL-to-Gate Logic Synthesis and Technology Mapping

The 8-bit reference architecture captures three unsigned operands and a select bit on each rising edge. Combinational logic computes `a + b` and `a − c` from the registered operands, then selects the sum when `sel_r` is high. The output register captures the selected result at the next rising edge. Both operations wrap modulo 256. The design has 25 input and select register bits and eight output register bits.

```mermaid
flowchart LR
    ABC["a, b, c"] --> REG["Operand registers"]
    REG --> ADD["a_r + b_r"]
    REG --> SUB["a_r − c_r"]
    SEL["sel"] --> SREG["Select register"]
    SREG --> MUX["8-bit multiplexer"]
    ADD --> MUX
    SUB --> MUX
    MUX --> Q["Output register q"]
```

## Genus synthesis flow

The run used Genus 21.19, a 45 nm HVT library at FF, 1.1 V, and 0 °C, and a 2.0 ns clock. Generic synthesis, mapping, and post-map optimization all used medium effort.

| Stage | Observed structure | Count | Genus schematic |
| --- | --- | ---: | --- |
| Elaboration | Inferred registers and generic add, subtract, and mux hierarchy | 176 leaf cells | [Elaborated](../figures/synthesis/genus-elaborated-datapath-schematic.png) |
| Generic synthesis | Flattened, technology-independent gates and flip-flops | 121 generic cells | [Generic](../figures/synthesis/genus-generic-datapath-schematic.png) |
| Technology mapping | HVT flip-flops, full adders, OAI gates, XNOR gates, and inverters | 59 standard cells | [Mapped](../figures/synthesis/genus-mapped-datapath-schematic.png) |
| Post-map optimization | Same mapped cell types, drive strengths, and connectivity | 59 standard cells | [Optimized](../figures/synthesis/genus-optimized-datapath-schematic.png) |

Generic synthesis reduced the leaf count from 176 to 121 (31.25%) and retained all 33 sequential elements. The mapped count reflects a different cell representation. Genus implemented the arithmetic with seven dedicated full-adder cells among 26 combinational cells. [Stage metrics](../data/synthesis-stages.csv)

## Mapped versus optimized netlist

The Genus Verilog diff showed a timestamp change only. The cell census independently confirmed 32 `DFFQXLHVT` and one `DFFHQX1HVT` flip-flop, with identical combinational cell types and counts. The netlist diff also checks the instance connections and drive-strength variants, which cell totals alone cannot establish. [Genus netlist diff](../figures/synthesis/genus-netlist-diff.png) · [Cell census after mapping](../figures/synthesis/genus-mapped-cell-mix.png) · [Cell census after optimization](../figures/synthesis/genus-optimized-cell-mix.png) · [Cell mix CSV](../data/synthesis-cell-mix.csv)

| Reported metric | Mapped | Optimized | Change |
| --- | ---: | ---: | ---: |
| Sequential / combinational cells | 33 / 26 | 33 / 26 | 0 / 0 |
| Cell area in timing-library units | 243.846 | 243.846 | 0 |
| Vectorless power | 54.2841 µW | 54.2841 µW | 0 µW |
| Worst setup slack | +1359 ps | +1359 ps | 0 ps |
| Total negative slack / setup violations | 0 ps / 0 | 0 ps / 0 | 0 ps / 0 |

Mapping already gave 1.359 ns of setup margin at the 2.0 ns target. Under those constraints, the optimization pass yielded no measured timing, area, or power improvement. Registers accounted for 80.36% of estimated power, combinational logic for 12.28%, and the clock for 7.36%. The area and vectorless power values describe the pre-layout estimate at this library corner. [Mapped area](../figures/synthesis/genus-mapped-cell-area.png) · [Optimized area](../figures/synthesis/genus-optimized-cell-area.png) · [Mapped power](../figures/synthesis/genus-mapped-vectorless-power.png) · [Optimized power](../figures/synthesis/genus-optimized-vectorless-power.png)

## Critical path and quality of results

The critical setup path ran from `sel_r_reg/CK` to `q_reg[7]/D` in both netlists. The registered select feeds mapped arithmetic logic through an inverter and an OAI22 gate, then passes through seven serial full-adder carry arcs and an XNOR. The arrival time was **614 ps**, including **78 ps** of clock-to-Q. A **27 ps** setup requirement left **1973 ps** of required time, yielding **1359 ps** of slack.

![Genus timing report listing seven full-adder carry arcs and 614 ps arrival at the output register.](../figures/synthesis/genus-critical-carry-chain.png)

The reported cumulative arrival rises from 150 ps at the entrance to the carry chain to 568 ps at its exit. The 418 ps difference accounts for about 68% of the total path arrival. A shorter carry topology could reduce that serial delay at the cost of additional logic or routing. The measured results cover the original architecture at one clock target and library corner. [Mapped setup summary](../figures/synthesis/genus-mapped-setup-summary.png) · [Optimized setup summary](../figures/synthesis/genus-optimized-setup-summary.png)

## Run the synthesis flow

Set `GENUS_LIB` to an authorized copy of the 45 nm HVT Liberty file and run from the repository root. The script writes timing, power, area, QoR, and netlists under `build/synthesis/`.

```sh
export GENUS_LIB=/path/to/fast_vdd1v0_basicCells_hvt.lib
genus -files synthesis/run_synthesis.tcl
```

To check a new run, compare the mapped and optimized netlists after filtering tool-generated timestamps. This Bash example retains declarations, instance types, and connectivity in the comparison.

```bash
diff -u \
  <(sed '/^[[:space:]]*\/\/[[:space:]]*Generated on:/d' build/synthesis/mapped-netlist.v) \
  <(sed '/^[[:space:]]*\/\/[[:space:]]*Generated on:/d' build/synthesis/optimized-netlist.v)
```

[SystemVerilog datapath](../synthesis/registered_arithmetic_datapath.sv) · [Clock constraint](../synthesis/constraints.sdc) · [Genus flow](../synthesis/run_synthesis.tcl)
