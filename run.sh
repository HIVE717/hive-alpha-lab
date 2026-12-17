#!/bin/bash
# usage: run.sh config strategy timerange name [fee]
mkdir -p res/$4 logs
python3 ft.py backtesting -c $1 -s $2 --timerange $3 --fee ${5:-0.004} --cache none --export trades --backtest-directory res/$4 > logs/$4.log 2>&1; echo "$4 $?"
