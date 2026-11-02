#!/bin/bash
echo "host=$(hostname)"; ls -d /usr/local/cuda* /opt/rocm* 2>/dev/null
for p in /usr/local/cuda/extras/demo_suite/bandwidthTest /usr/local/cuda*/extras/demo_suite/bandwidthTest $(ls -d /opt/rocm*/bin 2>/dev/null | sed "s|$|/rocm-bandwidth-test|") /opt/rocm*/bin/rocm_bandwidth_test; do [ -x "$p" ] && echo "FERRAMENTA $p"; done
command -v nvbandwidth rocm-bandwidth-test bandwidthTest nvidia-smi rocm-smi amd-smi nvcc hipcc 2>/dev/null
ls /usr/local/cuda/samples 2>/dev/null | head -3; nvcc --version 2>/dev/null | tail -2; hipcc --version 2>/dev/null | head -2
