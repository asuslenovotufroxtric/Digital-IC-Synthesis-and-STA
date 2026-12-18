proc synthesize_timing_netlist {} {
    set source_dir [file dirname [file normalize [info script]]]
    set out_dir [file normalize [file join $source_dir .. build sta-netlist]]
    set library [file normalize $::env(GENUS_LIB)]
    if {![file isfile $library]} {
        error "Liberty file not found: $library"
    }

    read_libs $library
    read_hdl -sv [file join $source_dir sequential_timing.sv]
    elaborate sequential_timing
    read_sdc [file join $source_dir baseline.sdc]

    set_db syn_generic_effort medium
    set_db syn_map_effort medium
    set_db syn_opt_effort medium

    syn_generic
    syn_map
    syn_opt

    file mkdir $out_dir
    write_hdl > [file join $out_dir sequential_timing_netlist.sv]
}

if {[catch {synthesize_timing_netlist} message]} {
    puts stderr $message
    exit 1
}
exit 0
