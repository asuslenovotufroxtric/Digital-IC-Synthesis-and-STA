proc run_timing {} {
    read_libs $::env(STA_LIBRARY)
    read_netlist $::env(STA_NETLIST) -top sequential_timing
    read_sdc $::env(STA_CONSTRAINTS)
    init_design
    update_timing
    check_timing > timing-check.rpt

    switch -- $::env(STA_PATH_GROUP) {
        register_to_register {
            set from [all_registers -output_pins]
            set to [all_registers -data_pins]
        }
        input_to_register {
            set from [get_ports {A B S}]
            set to [all_registers -data_pins]
        }
        register_to_output {
            set from [all_registers -output_pins]
            set to [get_ports Y]
        }
        default { error "Unknown path group: $::env(STA_PATH_GROUP)" }
    }

    report_timing -late -from $from -to $to -max_paths 10 > timing.rpt
}

if {[catch {run_timing} message]} {
    puts stderr $message
    exit 1
}
exit 0
