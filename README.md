# 🤖 Autonomous Crypto Trading Bot

**Mission:** Transform $100 into $1,000,000 in 1 year through AI-powered autonomous trading.

## 🎯 Strategy

- **Doubling Approach:** 14 successful doubles to reach $1M
- **AI-Driven:** Claude Sonnet 4.5 makes ALL decisions
- **Fully Autonomous:** Runs 24/7/365 without human intervention
- **Risk Managed:** 25% max drawdown with automatic protection

## 📊 How It Works

1. **Phase-Based Growth:** Progress through 14 phases, each requiring a 2x return
2. **Intelligent Scanning:** AI scans Binance every 2 hours for "doubler" opportunities
3. **Autonomous Execution:** AI makes decisions every 15 minutes and executes trades
4. **Self-Learning:** AI reflects every 4 hours and adapts strategy
5. **Risk Protection:** Automatic drawdown management and emergency stops

## 🚀 Quick Start

### 1. Installation

```bash
# Install dependencies
pip install -r requirements.txt --break-system-packages

# Create your .env file
cp .env.template .env
nano .env  # Add your API keys
```

### 2. Configuration

Edit `.env` with your API keys:
- Anthropic API key (for Claude)
- Binance API key & secret (START WITH TESTNET!)

### 3. Run the Bot

```bash
# Make sure USE_TESTNET=true in .env first!
python main.py
```

## ⚠️ IMPORTANT

1. **START WITH TESTNET** - Test thoroughly before live trading
2. **Real Money Risk** - Only use capital you can afford to lose
3. **No Guarantees** - Past performance doesn't guarantee future results
4. **Monitor Closely** - Especially during first few days

## 📈 Phase Progression

```
Phase 1:  $100 → $200
Phase 2:  $200 → $400
Phase 3:  $400 → $800
Phase 4:  $800 → $1,600
Phase 5:  $1,600 → $3,200
Phase 6:  $3,200 → $6,400
Phase 7:  $6,400 → $12,800
Phase 8:  $12,800 → $25,600
Phase 9:  $25,600 → $51,200
Phase 10: $51,200 → $102,400
Phase 11: $102,400 → $204,800
Phase 12: $204,800 → $409,600
Phase 13: $409,600 → $819,200
Phase 14: $819,200 → $1,000,000+ ✅
```

## 🛡️ Safety Features

- **25% Drawdown Limit** - Emergency stop if exceeded
- **Position Size Limits** - Phase-appropriate maximums
- **Stop Losses** - Every position has automatic stop loss
- **Take Profits** - Automatic 80% exit at 2x target
- **Market Crash Detection** - Auto-exit in extreme conditions

## 📁 Project Structure

```
crypto_trading_bot/
├── main.py                 # Main entry point
├── config/
│   └── settings.py         # Configuration & phase settings
├── src/
│   ├── agent/              # AI decision engine
│   ├── exchange/           # Binance connector
│   ├── database/           # Data persistence
│   ├── analysis/           # Market analysis
│   ├── risk/               # Risk management
│   └── monitoring/         # Dashboard & logs
├── data/                   # Database storage
└── logs/                   # Log files
```

## 🤝 Support

This is an experimental autonomous trading system. Use at your own risk.

## 📜 License

MIT License - Use at your own risk