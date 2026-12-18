# Attribution and tool inputs

The university provided both reference datapath architectures and the baseline timing setup. The 8-bit SystemVerilog implements the specified arithmetic behavior. The 4-bit SystemVerilog is the authorized university-provided reference RTL. My contributions cover implementing the synthesis and timing flows, comparing synthesis stages, automating the constraint sweeps, and analyzing the results.

Cadence Genus, Cadence Tempus, and the 45 nm standard-cell library are third-party tools and design inputs. Running the flows requires authorized access to the tools and Liberty file. The Genus flow generates a gate-level netlist for the STA runner.
