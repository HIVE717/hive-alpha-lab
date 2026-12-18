# ML/DL notes (owner, 20 pages, 2026-12-17): what we adopt

Source: 20-page "ML & DL complete notes" screenshots sent by Ethan. General ML textbook material.
Rule applied: adopt only what changes how HIVE Alpha tests or decides.

## ADOPT (process, starts now)
1. Walk-forward validation (time-series version of cross-validation, page 13).
   Plain k-fold shuffles time and leaks the future, so it is NOT allowed. Instead: fixed rules,
   rolling yearly folds 2014..2024 (BTC) / 2017..2024 (ETH) / 2021..2024 (SOL); report every fold,
   the median and the worst fold. Gives ~10 out-of-sample looks instead of one 2025 shot.
   Does NOT replace 2025 validation or the sealed 2026 holdout.
2. Count the knobs (bias-variance, pages 4 and 17). Every strategy card lists how many
   parameters were tuned and how many variants were tried. More tries = higher bar.
   Simpler rule wins a tie (regularization idea applied to rules).
3. Confusion matrix for every "signal" claim (pages 11-13). Move Hunter, regime gate and any
   entry filter report hits, misses, false alarms, precision, recall and the base rate.
   Example to run: bear gate = did it avoid the big drawdowns (recall) without skipping big rallies (false alarms)?
4. Threshold sweep / ROC view (page 12). Show a signal's results across all thresholds,
   not one hand-picked value. Directly prevents the L-068 mistake (post-hoc threshold).

## PARK (pre-register only; low prior)
5. Small supervised model (logistic regression or random forest, pages 6-7) predicting
   "big move in next N days" from regime/volatility features, with walk-forward only.
   Low prior: Move Hunter found 30/30 top pumps had no precursor. Max 1 experiment, judged by
   precision/recall vs base rate, not accuracy.

## REJECT (for now)
- XGBoost / deep learning / LSTM / RL: ~1,400-3,800 daily bars per coin is far too little;
  these overfit price data easily. Revisit only if a simple model shows real edge first.
- NLP / sentiment (TF-IDF, Word2Vec): needs a reliable news/social data feed we don't have.
- Agentic AI page: we already run this way (goal, plan, tools, memory, action).
