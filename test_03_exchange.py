"""
TEST 3: Exchange Connection (Binance)
Tests if your bot can connect to Binance and fetch data

⚠️ REQUIRES: Binance API keys in .env file!

SAVE THIS AS: test_03_exchange.py
RUN: python test_03_exchange.py
"""
import asyncio
from src.exchange.binance_connector import BinanceConnector
from src.exchange.market_data import MarketData
from config.settings import settings

async def test_exchange():
    print("=" * 60)
    print("TEST 3: EXCHANGE CONNECTION")
    print("=" * 60)
    
    # Check if API keys are set
    print("\n🔑 Checking API Keys...")
    if not settings.BINANCE_API_KEY:
        print("❌ BINANCE_API_KEY not set in .env!")
        print("\n📋 TO FIX:")
        print("1. Go to https://testnet.binance.vision/")
        print("2. Generate API key + secret")
        print("3. Create .env file (copy from .env.template)")
        print("4. Add your keys:")
        print("   BINANCE_API_KEY=your_key_here")
        print("   BINANCE_API_SECRET=your_secret_here")
        print("   USE_TESTNET=true")
        return
    
    print(f"✅ API Key found: {settings.BINANCE_API_KEY[:10]}...")
    print(f"✅ Using {'TESTNET' if settings.USE_TESTNET else 'LIVE'} mode")
    
    # Test 1: Connect to exchange
    print("\n✅ Test 1: Connect to Binance")
    exchange = BinanceConnector()
    connected = await exchange.connect()
    
    if not connected:
        print("❌ Failed to connect!")
        print("\n📋 POSSIBLE ISSUES:")
        print("1. API keys are incorrect")
        print("2. Not connected to internet")
        print("3. Binance testnet is down")
        return
    
    # Test 2: Get balance
    print("\n✅ Test 2: Get Account Balance")
    balance = await exchange.get_balance()
    usdt = balance.get(settings.BASE_CURRENCY, 0)
    print(f"   {settings.BASE_CURRENCY} Balance: ${usdt:.2f}")
    
    if len(balance) > 1:
        print(f"   Other balances:")
        for coin, amount in balance.items():
            if coin != settings.BASE_CURRENCY and amount > 0:
                print(f"      {coin}: {amount}")
    
    # Test 3: Get portfolio value
    print("\n✅ Test 3: Calculate Portfolio Value")
    portfolio_value = await exchange.get_portfolio_value()
    print(f"   Total Portfolio: ${portfolio_value:.2f}")
    
    # Test 4: Get BTC price
    print("\n✅ Test 4: Fetch Real-Time Price")
    btc_price = await exchange.get_price("BTC/USDT")
    if btc_price:
        print(f"   BTC Price: ${btc_price:,.2f}")
    else:
        print("   ❌ Could not fetch BTC price")
    
    # Test 5: Get ticker data
    print("\n✅ Test 5: Get Ticker Data")
    btc_ticker = await exchange.get_ticker("BTC/USDT")
    if btc_ticker:
        print(f"   Price: ${btc_ticker.get('last', 0):,.2f}")
        print(f"   24h Change: {btc_ticker.get('percentage', 0):.2f}%")
        print(f"   24h Volume: ${btc_ticker.get('quoteVolume', 0):,.0f}")
        print(f"   24h High: ${btc_ticker.get('high', 0):,.2f}")
        print(f"   24h Low: ${btc_ticker.get('low', 0):,.2f}")
    
    # Test 6: Scan market
    print("\n✅ Test 6: Market Scan (Top 10 by Volume)")
    candidates = await exchange.scan_market(min_volume=1000000)
    print(f"   Found {len(candidates)} tradeable pairs")
    print(f"\n   Top 10:")
    for i, coin in enumerate(candidates[:10], 1):
        print(f"   {i}. {coin['coin']:8s} ${coin['price']:12,.6f} "
              f"({coin['change_24h']:+6.2f}%) Vol: ${coin['volume_24h']:,.0f}")
    
    # Test 7: Get open positions
    print("\n✅ Test 7: Open Positions")
    positions = await exchange.get_open_positions()
    if positions:
        print(f"   {len(positions)} open positions:")
        for pos in positions:
            print(f"      {pos['coin']}: {pos['quantity']} @ ${pos['current_price']:.6f} = ${pos['current_value']:.2f}")
    else:
        print("   No open positions")
    
    await exchange.close()
    print("\n   Exchange connection closed")
    
    print("\n" + "=" * 60)
    print("EXCHANGE TEST COMPLETE")
    print("=" * 60)

async def test_market_data():
    print("\n" + "=" * 60)
    print("TEST 3B: MARKET DATA ANALYSIS")
    print("=" * 60)
    
    exchange = BinanceConnector()
    await exchange.connect()
    
    market = MarketData(exchange)
    
    # Test 1: Market overview
    print("\n✅ Test 1: Market Overview")
    overview = await market.get_market_overview()
    if overview:
        print(f"   BTC Price: ${overview.get('btc_price', 0):,.2f}")
        print(f"   24h Change: {overview.get('btc_24h_change', 0):.2f}%")
        print(f"   Trend: {overview.get('btc_trend', 'N/A')}")
        print(f"   Sentiment: {overview.get('market_sentiment', 'N/A')}")
        print(f"   Volatility: {overview.get('volatility', 'N/A')}")
    
    # Test 2: Top gainers
    print("\n✅ Test 2: Top Gainers (24h)")
    gainers = await market.get_top_gainers(5)
    for i, coin in enumerate(gainers, 1):
        print(f"   {i}. {coin['coin']:8s} +{coin['change_24h']:.2f}%")
    
    # Test 3: Top losers
    print("\n✅ Test 3: Top Losers (24h)")
    losers = await market.get_top_losers(5)
    for i, coin in enumerate(losers, 1):
        print(f"   {i}. {coin['coin']:8s} {coin['change_24h']:.2f}%")
    
    # Test 4: High volume coins
    print("\n✅ Test 4: Highest Volume Coins")
    high_vol = await market.get_high_volume_coins(5)
    for i, coin in enumerate(high_vol, 1):
        print(f"   {i}. {coin['coin']:8s} ${coin['volume_24h']:,.0f}")
    
    await exchange.close()
    
    print("\n" + "=" * 60)
    print("MARKET DATA TEST COMPLETE")
    print("=" * 60)

async def main():
    try:
        await test_exchange()
        await test_market_data()
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        print("\n📋 CHECK:")
        print("1. API keys are correct in .env")
        print("2. USE_TESTNET=true in .env")
        print("3. Internet connection is working")
        print("4. Binance testnet is accessible")

if __name__ == "__main__":
    asyncio.run(main())