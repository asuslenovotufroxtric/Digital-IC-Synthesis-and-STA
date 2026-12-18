# Digital IC Synthesis and STA

Two digital IC case studies from my university coursework. I synthesized and analyzed an 8-bit reference datapath in Cadence Genus and automated constraint sweeps on a separate 4-bit reference datapath in Cadence Tempus.

## RTL-to-gate synthesis and technology mapping

I followed the datapath from elaboration through generic synthesis, technology mapping, and post-map optimization. The mapped datapath used **59 HVT standard cells**, including 33 flip-flops. At a **2.0 ns** clock period (500 MHz), the worst reported setup path had **+1.359 ns** slack and zero total negative slack.

![Cadence Genus schematic of the 8-bit datapath after HVT standard-cell mapping.](figures/synthesis/genus-mapped-datapath-schematic.png)

*The mapped schematic shows the staged arithmetic logic and the output register bank at right.*

| Metric | After mapping | After optimization |
| --- | ---: | ---: |
| Standard cells | 59 | 59 |
| Cell area in library units | 243.846 | 243.846 |
| Vectorless power | 54.2841 µW | 54.2841 µW |
| Worst setup slack | +1.359 ns | +1.359 ns |

[Datapath architecture, Genus flow, and critical path](docs/logic-synthesis.md)

## Automated STA and constraint sensitivity

I ran **15 Tempus scenarios** on a fixed netlist, varying one clock or I/O constraint at a time. The worst path endpoints remained consistent within each group. All 15 late-timing scenarios met their requirements.

| Constraint varied | Path group | Slack sensitivity | Lowest observed slack |
| --- | --- | ---: | ---: |
| Clock period | Register → Register | +1 ns/ns | 0.315 ns |
| Maximum input delay | Input → Register | −1 ns/ns | 0.370 ns |
| Maximum output delay | Register → Output | −1 ns/ns | 0.339 ns |

![Five measured points per path group show slack rising with clock period and falling with either maximum I/O delay.](figures/timing-constraint-sensitivity.png)

[Timing model, path analysis, and batch workflow](docs/timing-sensitivity.md)

## Measurement scope

Genus results are pre-layout estimates. The Tempus sweeps use an ideal clock and a synthesized netlist without extracted parasitics. They cover late timing only. [Numerical datasets](data/README.md) · [Attribution and tool inputs](docs/attribution.md)
