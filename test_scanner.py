import asyncio
from src.exchange.binance_connector import BinanceConnector

async def test_scanner():
    print("Testing market scanner...")
    
    # Connect
    exchange = BinanceConnector()
    await exchange.connect()
    
    # Scan market
    print("\nScanning market for coins with >$1M volume...")
    coins = await exchange.scan_market(min_volume=1000000)
    
    print(f"\n✅ Found {len(coins)} coins!")
    print("\nTop 20 by volume:")
    print("=" * 60)
    
    for i, coin in enumerate(coins[:20], 1):
        print(f"{i:2d}. {coin['coin']:8s} ${coin['price']:>12,.2f}  Vol: ${coin['volume_24h']:>15,.0f}  Change: {coin['change_24h']:>6.2f}%")
    
    await exchange.close()
    print("\nTest complete!")

if __name__ == "__main__":
    asyncio.run(test_scanner())