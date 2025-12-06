"""
Market Data & Analysis - Gets market conditions and top coins

INSTALLATION INSTRUCTIONS:
Save this as: src/exchange/market_data.py

This analyzes the overall market and finds interesting coins:
- Market sentiment (based on BTC)
- Top gainers/losers
- High volume coins
- Individual coin metrics
"""
from typing import Dict, List, Optional
from src.exchange.binance_connector import BinanceConnector


class MarketData:
    """Market data and analysis"""
    
    def __init__(self, exchange: BinanceConnector):
        self.exchange = exchange
    
    async def get_market_overview(self) -> Dict:
        """
        Get overall market overview (uses BTC as indicator)
        
        Returns sentiment, trend, BTC price/change
        """
        try:
            # Get BTC as market indicator
            btc_ticker = await self.exchange.get_ticker("BTC/USDT")
            
            if not btc_ticker:
                return {}
            
            btc_price = btc_ticker.get('last', 0)
            btc_change_24h = btc_ticker.get('percentage', 0)
            
            # Determine market sentiment
            if btc_change_24h > 5:
                sentiment = "EXTREME_GREED"
            elif btc_change_24h > 2:
                sentiment = "GREED"
            elif btc_change_24h > -2:
                sentiment = "NEUTRAL"
            elif btc_change_24h > -5:
                sentiment = "FEAR"
            else:
                sentiment = "EXTREME_FEAR"
            
            # Determine trend
            if btc_change_24h > 3:
                trend = "STRONG_UP"
            elif btc_change_24h > 1:
                trend = "UP"
            elif btc_change_24h > -1:
                trend = "SIDEWAYS"
            elif btc_change_24h > -3:
                trend = "DOWN"
            else:
                trend = "STRONG_DOWN"
            
            # Determine volatility
            btc_high = btc_ticker.get('high', btc_price)
            btc_low = btc_ticker.get('low', btc_price)
            volatility_range = ((btc_high - btc_low) / btc_low) * 100
            
            if volatility_range > 5:
                volatility = "EXTREME"
            elif volatility_range > 3:
                volatility = "HIGH"
            elif volatility_range > 1.5:
                volatility = "NORMAL"
            else:
                volatility = "LOW"
            
            return {
                'btc_price': btc_price,
                'btc_24h_change': btc_change_24h,
                'btc_trend': trend,
                'market_sentiment': sentiment,
                'volatility': volatility,
                'timestamp': btc_ticker.get('timestamp')
            }
            
        except Exception as e:
            print(f"Error getting market overview: {e}")
            return {}
    
    async def get_coin_metrics(self, symbol: str) -> Dict:
        """
        Get detailed metrics for a specific coin
        
        Returns price, volume, change, highs/lows, etc.
        """
        try:
            ticker = await self.exchange.get_ticker(symbol)
            if not ticker:
                return {}
            
            return {
                'symbol': symbol,
                'price': ticker.get('last', 0),
                'change_24h': ticker.get('percentage', 0),
                'volume_24h': ticker.get('quoteVolume', 0),
                'high_24h': ticker.get('high', 0),
                'low_24h': ticker.get('low', 0),
                'bid': ticker.get('bid', 0),
                'ask': ticker.get('ask', 0),
            }
            
        except Exception as e:
            print(f"Error getting metrics for {symbol}: {e}")
            return {}
    
    async def get_top_gainers(self, limit: int = 10) -> List[Dict]:
        """
        Get top gaining coins by 24h %
        
        Returns list of coins sorted by highest gain
        """
        try:
            candidates = await self.exchange.scan_market(min_volume=1000000)
            
            # Sort by 24h change (descending)
            gainers = sorted(candidates, key=lambda x: x['change_24h'], reverse=True)
            return gainers[:limit]
            
        except Exception as e:
            print(f"Error getting top gainers: {e}")
            return []
    
    async def get_top_losers(self, limit: int = 10) -> List[Dict]:
        """
        Get top losing coins by 24h %
        
        Returns list of coins sorted by biggest loss
        """
        try:
            candidates = await self.exchange.scan_market(min_volume=1000000)
            
            # Sort by 24h change (ascending)
            losers = sorted(candidates, key=lambda x: x['change_24h'])
            return losers[:limit]
            
        except Exception as e:
            print(f"Error getting top losers: {e}")
            return []
    
    async def get_high_volume_coins(self, limit: int = 20) -> List[Dict]:
        """
        Get coins with highest 24h volume
        
        Returns list sorted by volume
        """
        try:
            candidates = await self.exchange.scan_market(min_volume=1000000)
            
            # Already sorted by volume in scan_market
            return candidates[:limit]
            
        except Exception as e:
            print(f"Error getting high volume coins: {e}")
            return []
    
    async def get_breakout_candidates(self, limit: int = 10) -> List[Dict]:
        """
        Get potential breakout candidates
        
        Looks for: High volume + positive momentum
        """
        try:
            candidates = await self.exchange.scan_market(min_volume=2000000)
            
            # Filter for positive momentum
            breakouts = [c for c in candidates if c['change_24h'] > 0]
            
            # Sort by combination of volume and change
            breakouts.sort(
                key=lambda x: x['volume_24h'] * (1 + x['change_24h']/100),
                reverse=True
            )
            
            return breakouts[:limit]
            
        except Exception as e:
            print(f"Error getting breakout candidates: {e}")
            return []