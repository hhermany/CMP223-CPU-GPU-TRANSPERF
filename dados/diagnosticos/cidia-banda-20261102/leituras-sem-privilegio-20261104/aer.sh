#!/usr/bin/env bash
for d in 0000:af:00.0 0000:ae:00.0 0000:d8:00.0 0000:d7:00.0; do
  echo "== $d"; for f in aer_dev_correctable aer_dev_nonfatal aer_dev_fatal aer_rootport_total_err_cor aer_rootport_total_err_nonfatal aer_rootport_total_err_fatal; do
    [ -r /sys/bus/pci/devices/$d/$f ] && { echo "-- $f"; grep -v " 0$" /sys/bus/pci/devices/$d/$f; }; done; done
uptime
