module fifo #(parameter D=2, SWAP=0)(
 input logic clk,reset,valid,ready,
 input logic [7:0] tag,
 output wire take,give,accept,
 output wire [7:0] head,
 output integer rd,wr,count
);
 logic [7:0] mem [0:D-1];
 assign head = count==0 ? 0 : mem[rd];
 assign give = count>0 && ready;
 assign accept = count<D || (SWAP && give);
 assign take = valid && accept;
 always @(posedge clk) begin
   if(reset) begin rd<=0;wr<=0;count<=0;end
   else begin
     if(take) begin mem[wr]<=tag; wr<=wr==D-1 ? 0 : wr+1; end
     if(give) rd<=rd==D-1 ? 0 : rd+1;
     case ({take,give})
       2'b10:count<=count+1;
       2'b01:count<=count-1;
       default:count<=count;
     endcase
   end
 end
endmodule
module bench #(parameter D=2, SWAP=0);
 logic clk=0,reset=1,valid,ready;
 logic [7:0] tag;
 wire take,give,accept;
 wire [7:0] head;
 wire [31:0] rd,wr,count;
 fifo #(D,SWAP) dut(.*);
 integer i,n,seed,got;
 initial begin
   if(D==2) begin $dumpfile(SWAP ? "swap.vcd":"base.vcd"); $dumpvars(0,bench); end
   #5 clk=1; #5 clk=0; reset=0; n=1;seed=23;
   for(i=1;i<=205;i=i+1) begin
     valid=i<=5 ? n<=3 : (valid && !got) || ($random(seed)%3!=0);
     tag=valid ? (n<=3?n:4+n%5) : 0;
     ready=i<=5 ? i>=4 : $random(seed)&1;
     #4;
     got=take;
     $write("%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,%0d,",i,count,rd,wr,tag,ready,accept,take,give,head);
     #1 clk=1; #1;
     $display("%0d,%0d,%0d,%0d",count,rd,wr,head);
     #4 clk=0;
     if(got)n=n+1;
   end
   $finish;
 end
endmodule
