set -eu
dest=../../../../out/gpu/research/round3
for d in 2 3 5; do
 for s in 0 1; do
  iverilog -g2012 -s bench -Pbench.D=$d -Pbench.SWAP=$s -o "$dest/sim" queue.sv
  vvp "$dest/sim" > "$dest/raw"
  grep '^[0-9]*,' "$dest/raw" > q$d$s.csv
 done
done
