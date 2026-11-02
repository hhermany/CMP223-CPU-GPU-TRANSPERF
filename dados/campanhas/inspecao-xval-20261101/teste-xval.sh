#!/bin/bash
set -e; cd /home/users/hhermany/cmp223-etapa3-runs/inspecao; H=$(hostname)
if command -v nvcc >/dev/null; then nvcc -O3 -std=c++17 bw_events.cu -o bw_$H $( [ -x /usr/bin/g++-11 ] && echo -ccbin /usr/bin/g++-11 ); else hipcc -O3 -std=c++17 bw_events_hip.cpp -o bw_$H; fi
./bw_$H 3 1 > teste-xval-$H.csv; wc -l teste-xval-$H.csv; grep -c ",OK$" teste-xval-$H.csv; grep -E "268435456|1024," teste-xval-$H.csv
