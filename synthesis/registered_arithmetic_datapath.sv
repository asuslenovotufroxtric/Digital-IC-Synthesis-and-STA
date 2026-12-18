module registered_arithmetic_datapath (
    input  logic       clk,
    input  logic       sel,
    input  logic [7:0] a,
    input  logic [7:0] b,
    input  logic [7:0] c,
    output logic [7:0] q
);
    logic [7:0] a_r, b_r, c_r;
    logic       sel_r;
    logic [7:0] sum, difference;

    assign sum = a_r + b_r;
    assign difference = a_r - c_r;

    always_ff @(posedge clk) begin
        a_r   <= a;
        b_r   <= b;
        c_r   <= c;
        sel_r <= sel;
        q     <= sel_r ? sum : difference;
    end
endmodule
