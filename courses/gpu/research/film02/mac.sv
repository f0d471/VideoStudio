module mac(input logic clk,reset,en,input logic signed [7:0] a,b,
output logic signed [16:0] q,output logic signed [15:0] product,output logic signed [16:0] sum);
 assign product=a*b;
 assign sum=q+product;
 always_ff @(posedge clk)
   if(reset) q<=0;
   else if(en) q<=sum;
endmodule
module bench;
 logic clk=0,reset=1,en=0;
 logic signed [7:0] a,b;
 wire signed [16:0] q,sum;
 wire signed [15:0] product;
 mac dut(.*);
 task cycle(input integer x,y,v,want);
 begin
  a=x;b=y;en=v;#4;
  $write("%0d,%0d,%0d,%0d,%0d,%0d,",a,b,en,q,product,sum);
  clk=1;#1;
  if(q!==want)$fatal;
  $display("%0d",q);
  #4;clk=0;#1;
 end
 endtask
 initial begin
  clk=1;#1;clk=0;reset=0;
  $display("a,b,en,before,product,sum,after");
  cycle(2,4,1,8);cycle(3,5,1,23);cycle(9,9,0,23);cycle(-3,5,1,8);
 end
endmodule
