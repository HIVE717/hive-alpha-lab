import sys, offline_markets  # noqa: F401  (patches ccxt before Freqtrade starts)
from freqtrade.main import main
sys.exit(main())
