#!/bin/bash
# Baseline grid on the development window only (2021-2024). 2025 = validation, 2026 = sealed holdout.
mkdir -p user_data/backtest_results logs
for s in BaselineEMATrend BaselineDonchian BaselineRSI2; do
 for tf in 1h 4h; do
  for fee in 0.004 0.008; do
   n="${s}_${tf}_fee${fee}"
   python3 ft.py backtesting -c config.json -s $s -i $tf --timerange 20210101-20250101 --fee $fee --cache none \
     --export trades --backtest-filename user_data/backtest_results/$n > logs/$n.log 2>&1
   echo "$n exit $?"
  done
 done
done
echo GRID_DONE
