# Logic Synthesis and Technology Mapping of an 8-bit Registered Arithmetic Datapath

The rising edge captures three unsigned operands and a select bit. Combinational logic computes `a + b` and `a − c` from the registered operands, then selects the sum when `sel_r` is high. The output register captures the selected result at the next rising edge. Both operations wrap modulo 256. The design has 25 input and select register bits and eight output register bits.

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

| Stage | Observed structure | Count |
| --- | --- | ---: |
| Elaboration | Register bits and generic add, subtract, and mux hierarchy | 176 leaf cells |
| Generic synthesis | Flattened generic gates and flip-flops | 121 generic cells |
| Technology mapping | Library flip-flops, full adders, OAI gates, XNOR gates, and inverters | 59 standard cells |
| Post-map optimization | Same mapped cell types, drive strengths, and connectivity | 59 standard cells |

Generic synthesis reduced the leaf count from 176 to 121 (31.25%) and retained all 33 sequential elements. The mapped count reflects a different cell representation. The mapped netlist used seven full-adder cells and 26 combinational cells in total. [Stage metrics](../data/synthesis-stages.csv)

[Generic schematic](../figures/synthesis/genus-generic-datapath-schematic.png) · [Mapped schematic](../figures/synthesis/genus-mapped-datapath-schematic.png) · [Post-optimization schematic](../figures/synthesis/genus-optimized-datapath-schematic.png)

## Critical path and quality of results

The critical setup path ran from `sel_r_reg/CK` to `q_reg[7]/D`. It passed through an inverter, an OAI22 gate, seven full-adder carry stages, and an XNOR. The arrival time was **614 ps**, including **78 ps** of clock-to-Q. A **27 ps** setup requirement left **1973 ps** of required time, yielding **1359 ps** of slack.

![Genus timing report listing seven full-adder carry arcs and 614 ps arrival at the output register.](../figures/synthesis/genus-critical-carry-chain.png)

[Genus setup summary](../figures/synthesis/genus-optimized-setup-summary.png)

Mapping and optimization both reported zero setup violations, zero total negative slack, 243.846 in timing-library area units, and 54.2841 µW of estimated vectorless power. The netlist comparison confirmed identical cell instances and connections across the two stages. Registers accounted for 80.36% of the power estimate, logic for 12.28%, and the clock for 7.36%.

[Genus cell area report](../figures/synthesis/genus-optimized-cell-area.png) · [Genus power breakdown](../figures/synthesis/genus-optimized-vectorless-power.png)

## Run the synthesis flow

Set `GENUS_LIB` to an authorized copy of the 45 nm HVT Liberty file and run from the repository root. The script writes timing, power, area, QoR, and netlists under `build/synthesis/`.

```sh
export GENUS_LIB=/path/to/fast_vdd1v0_basicCells_hvt.lib
genus -files synthesis/run_synthesis.tcl
```

[SystemVerilog datapath](../synthesis/registered_arithmetic_datapath.sv) · [Clock constraint](../synthesis/constraints.sdc) · [Genus flow](../synthesis/run_synthesis.tcl)
