proc run_synthesis {} {
    set source_dir [file dirname [file normalize [info script]]]
    set out_dir [file normalize [file join $source_dir .. build synthesis]]
    set library [file normalize $::env(GENUS_LIB)]
    file mkdir $out_dir

    read_libs $library
    read_hdl -sv [file join $source_dir registered_arithmetic_datapath.sv]
    elaborate registered_arithmetic_datapath
    read_sdc [file join $source_dir constraints.sdc]

    set_db syn_generic_effort medium
    set_db syn_map_effort medium
    set_db syn_opt_effort medium

    syn_generic
    report_gates > [file join $out_dir generic_cells.rpt]
    write_hdl -generic > [file join $out_dir generic_netlist.v]

    foreach {stage command} {mapped syn_map optimized syn_opt} {
        $command
        report_timing > [file join $out_dir $stage-timing.rpt]
        report_power  > [file join $out_dir $stage-power.rpt]
        report_area   > [file join $out_dir $stage-area.rpt]
        report_qor    > [file join $out_dir $stage-qor.rpt]
        write_hdl     > [file join $out_dir $stage-netlist.v]
    }
}

if {[catch {run_synthesis} message]} {
    puts stderr $message
    exit 1
}
exit 0
