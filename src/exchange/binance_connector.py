"""
Binance Exchange Connector - PUBLIC-ONLY MODE

This version works WITHOUT authentication!
- Gets REAL market data from Binance
- Simulates balance and trading internally
- Perfect for testing AI logic with real market conditions

INSTALLATION:
Replace src/exchange/binance_connector.py with this file
"""
import ccxt.async_support as ccxt
from typing import Dict, List, Optional, Any
from datetime import datetime
import asyncio
from config.settings import settings


class BinanceConnector:
    """Async Binance exchange connector - Public-Only Mode"""
    
    def __init__(self):
        self.exchange: Optional[ccxt.binance] = None
        self.is_testnet = settings.USE_TESTNET
        self.is_connected = False
        
        # Simulated balance (paper trading)
        self.simulated_balance = {
            settings.BASE_CURRENCY: settings.INITIAL_CAPITAL
        }
        self.simulated_positions = {}  # {coin: {'quantity': X, 'entry_price': Y}}
        
    async def connect(self) -> bool:
        """Initialize exchange connection - PUBLIC ONLY"""
        try:
            # Create exchange for PUBLIC data only (no authentication needed!)
            self.exchange = ccxt.binance({
                'enableRateLimit': True,
                'options': {
                    'defaultType': 'spot',
                }
            })
            
            # Test public endpoint
            btc_ticker = await self.exchange.fetch_ticker('BTC/USDT')
            
            self.is_connected = True
            print(f"✅ Connected to Binance (PUBLIC-ONLY MODE)")
            print(f"💹 BTC Price: ${btc_ticker['last']:,.2f}")
            print(f"💰 Simulated {settings.BASE_CURRENCY} Balance: ${self.simulated_balance[settings.BASE_CURRENCY]:.2f}")
            print(f"🧪 All trading is SIMULATED (no real money)")
            
            return True
            
        except Exception as e:
            print(f"❌ Failed to connect to Binance: {e}")
            self.is_connected = False
            return False
    
    async def close(self):
        """Close exchange connection"""
        if self.exchange:
            await self.exchange.close()
            self.is_connected = False
    
    # ==========================================
    # BALANCE & PORTFOLIO (SIMULATED)
    # ==========================================
    
    async def get_balance(self) -> Dict[str, float]:
        """Get simulated balances"""
        balance = dict(self.simulated_balance)
        
        # Add positions as balance
        for coin, pos in self.simulated_positions.items():
            balance[coin] = pos['quantity']
        
        return balance
    
    async def get_usdt_balance(self) -> float:
        """Get simulated USDT balance"""
        return self.simulated_balance.get(settings.BASE_CURRENCY, 0.0)
    
    async def get_portfolio_value(self) -> float:
        """Calculate total portfolio value"""
        try:
            total_value = self.simulated_balance.get(settings.BASE_CURRENCY, 0)
            
            # Add value of all positions
            for coin, pos in self.simulated_positions.items():
                symbol = f"{coin}/{settings.BASE_CURRENCY}"
                try:
                    ticker = await self.get_ticker(symbol)
                    if ticker:
                        total_value += pos['quantity'] * ticker['last']
                except:
                    continue
            
            return total_value
        except Exception as e:
            print(f"Error calculating portfolio value: {e}")
            return self.simulated_balance.get(settings.BASE_CURRENCY, 0)
    
    async def get_open_positions(self) -> List[Dict]:
        """Get simulated open positions"""
        positions = []
        
        for coin, pos in self.simulated_positions.items():
            symbol = f"{coin}/{settings.BASE_CURRENCY}"
            try:
                ticker = await self.get_ticker(symbol)
                if ticker:
                    current_price = ticker['last']
                    current_value = pos['quantity'] * current_price
                    
                    positions.append({
                        'coin': coin,
                        'symbol': symbol,
                        'quantity': pos['quantity'],
                        'current_price': current_price,
                        'current_value': current_value,
                        'entry_price': pos.get('entry_price', current_price)
                    })
            except:
                continue
        
        return positions
    
    # ==========================================
    # MARKET DATA (REAL FROM BINANCE!)
    # ==========================================
    
    async def get_ticker(self, symbol: str) -> Optional[Dict]:
        """Get REAL ticker data from Binance"""
        try:
            ticker = await self.exchange.fetch_ticker(symbol)
            return ticker
        except Exception as e:
            # print(f"Error fetching ticker for {symbol}: {e}")
            return None
    
    async def get_price(self, symbol: str) -> Optional[float]:
        """Get REAL current price"""
        ticker = await self.get_ticker(symbol)
        return ticker['last'] if ticker else None
    
    async def get_ohlcv(self, symbol: str, timeframe: str = '1h', limit: int = 100) -> List:
        """Get REAL OHLCV data"""
        try:
            ohlcv = await self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
            return ohlcv
        except Exception as e:
            print(f"Error fetching OHLCV for {symbol}: {e}")
            return []
    
    async def get_orderbook(self, symbol: str, limit: int = 20) -> Optional[Dict]:
        """Get REAL order book"""
        try:
            orderbook = await self.exchange.fetch_order_book(symbol, limit)
            return orderbook
        except Exception as e:
            print(f"Error fetching orderbook for {symbol}: {e}")
            return None
    
    async def get_24h_volume(self, symbol: str) -> Optional[float]:
        """Get REAL 24h volume"""
        ticker = await self.get_ticker(symbol)
        return ticker.get('quoteVolume') if ticker else None
    
    async def get_24h_change(self, symbol: str) -> Optional[float]:
        """Get REAL 24h change"""
        ticker = await self.get_ticker(symbol)
        return ticker.get('percentage') if ticker else None
    
    # ==========================================
    # MARKET SCANNING (REAL DATA!)
    # ==========================================
    
    async def get_all_tickers(self) -> Dict[str, Dict]:
        """Get ALL REAL tickers"""
        try:
            tickers = await self.exchange.fetch_tickers()
            return tickers
        except Exception as e:
            print(f"Error fetching all tickers: {e}")
            return {}
    
    async def scan_market(self, min_volume: float = 1000000) -> List[Dict]:
        """Scan REAL market data"""
        try:
            all_tickers = await self.get_all_tickers()
            
            candidates = []
            for symbol, ticker in all_tickers.items():
                if not symbol.endswith(f"/{settings.BASE_CURRENCY}"):
                    continue
                
                volume = ticker.get('quoteVolume', 0)
                if volume < min_volume:
                    continue
                
                coin = symbol.replace(f"/{settings.BASE_CURRENCY}", "")
                
                candidates.append({
                    'symbol': symbol,
                    'coin': coin,
                    'price': ticker.get('last', 0),
                    'volume_24h': volume,
                    'change_24h': ticker.get('percentage', 0),
                    'high_24h': ticker.get('high', 0),
                    'low_24h': ticker.get('low', 0)
                })
            
            candidates.sort(key=lambda x: x['volume_24h'], reverse=True)
            return candidates
            
        except Exception as e:
            print(f"Error scanning market: {e}")
            return []
    
    # ==========================================
    # ORDER EXECUTION (SIMULATED!)
    # ==========================================
    
    async def place_market_buy(self, symbol: str, amount_usdt: float) -> Optional[Dict]:
        """SIMULATED market buy"""
        try:
            # Get REAL price
            ticker = await self.get_ticker(symbol)
            if not ticker:
                print(f"Cannot get price for {symbol}")
                return None
            
            price = ticker['last']
            quantity = amount_usdt / price
            
            # Check simulated balance
            current_balance = self.simulated_balance.get(settings.BASE_CURRENCY, 0)
            if current_balance < amount_usdt:
                print(f"❌ Insufficient simulated balance: ${current_balance:.2f} < ${amount_usdt:.2f}")
                return None
            
            # Simulate trade
            coin = symbol.split('/')[0]
            
            print(f"🔵 SIMULATED BUY: {quantity:.8f} {symbol} @ ${price:.2f} = ${amount_usdt:.2f}")
            
            # Update simulated balance
            self.simulated_balance[settings.BASE_CURRENCY] -= amount_usdt
            
            # Add to simulated positions
            if coin in self.simulated_positions:
                # Average up
                old_qty = self.simulated_positions[coin]['quantity']
                old_price = self.simulated_positions[coin]['entry_price']
                new_qty = old_qty + quantity
                new_avg_price = ((old_qty * old_price) + (quantity * price)) / new_qty
                
                self.simulated_positions[coin] = {
                    'quantity': new_qty,
                    'entry_price': new_avg_price
                }
            else:
                self.simulated_positions[coin] = {
                    'quantity': quantity,
                    'entry_price': price
                }
            
            print(f"✅ Simulated buy executed")
            
            # Return order structure
            return {
                'id': f'SIM_{datetime.utcnow().timestamp()}',
                'symbol': symbol,
                'type': 'market',
                'side': 'buy',
                'price': price,
                'amount': quantity,
                'cost': amount_usdt,
                'timestamp': datetime.utcnow().isoformat(),
                'status': 'closed',
                'simulated': True
            }
            
        except Exception as e:
            print(f"❌ Error simulating buy for {symbol}: {e}")
            return None
    
    async def place_market_sell(self, symbol: str, quantity: float) -> Optional[Dict]:
        """SIMULATED market sell"""
        try:
            # Get REAL price
            ticker = await self.get_ticker(symbol)
            if not ticker:
                print(f"Cannot get price for {symbol}")
                return None
            
            price = ticker['last']
            coin = symbol.split('/')[0]
            
            # Check simulated position
            if coin not in self.simulated_positions:
                print(f"❌ No simulated position for {coin}")
                return None
            
            available = self.simulated_positions[coin]['quantity']
            if available < quantity:
                print(f"❌ Insufficient simulated position: {available:.8f} < {quantity:.8f}")
                return None
            
            amount_usdt = quantity * price
            
            print(f"🔴 SIMULATED SELL: {quantity:.8f} {symbol} @ ${price:.2f} = ${amount_usdt:.2f}")
            
            # Update simulated balance
            self.simulated_balance[settings.BASE_CURRENCY] += amount_usdt
            
            # Update simulated position
            self.simulated_positions[coin]['quantity'] -= quantity
            if self.simulated_positions[coin]['quantity'] <= 0:
                del self.simulated_positions[coin]
            
            print(f"✅ Simulated sell executed")
            
            return {
                'id': f'SIM_{datetime.utcnow().timestamp()}',
                'symbol': symbol,
                'type': 'market',
                'side': 'sell',
                'price': price,
                'amount': quantity,
                'cost': amount_usdt,
                'timestamp': datetime.utcnow().isoformat(),
                'status': 'closed',
                'simulated': True
            }
            
        except Exception as e:
            print(f"❌ Error simulating sell for {symbol}: {e}")
            return None
    
    async def place_limit_buy(self, symbol: str, quantity: float, price: float) -> Optional[Dict]:
        """Simulated limit buy (executes as market for simplicity)"""
        amount_usdt = quantity * price
        return await self.place_market_buy(symbol, amount_usdt)
    
    async def place_limit_sell(self, symbol: str, quantity: float, price: float) -> Optional[Dict]:
        """Simulated limit sell (executes as market for simplicity)"""
        return await self.place_market_sell(symbol, quantity)
    
    async def cancel_order(self, order_id: str, symbol: str) -> bool:
        """Simulated cancel (always succeeds)"""
        print(f"✅ Simulated order {order_id} cancelled")
        return True
    
    async def get_order_status(self, order_id: str, symbol: str) -> Optional[Dict]:
        """Simulated order status"""
        return {
            'id': order_id,
            'status': 'closed',
            'simulated': True
        }
    
    # ==========================================
    # POSITION MANAGEMENT (SIMULATED)
    # ==========================================
    
    async def close_position(self, coin: str, percentage: float = 100) -> Optional[Dict]:
        """Close simulated position"""
        if coin not in self.simulated_positions:
            print(f"No simulated position for {coin}")
            return None
        
        quantity = self.simulated_positions[coin]['quantity'] * (percentage / 100)
        symbol = f"{coin}/{settings.BASE_CURRENCY}"
        
        return await self.place_market_sell(symbol, quantity)
    
    async def close_all_positions(self) -> List[Dict]:
        """Close ALL simulated positions"""
        results = []
        coins_to_close = list(self.simulated_positions.keys())
        
        print(f"🚨 CLOSING ALL SIMULATED POSITIONS ({len(coins_to_close)} positions)")
        
        for coin in coins_to_close:
            result = await self.close_position(coin, 100)
            if result:
                results.append(result)
            await asyncio.sleep(0.1)
        
        print(f"✅ Closed {len(results)} simulated positions")
        return results
    
    # ==========================================
    # UTILITY
    # ==========================================
    
    async def test_connection(self) -> bool:
        """Test connection"""
        try:
            await self.exchange.fetch_ticker('BTC/USDT')
            return True
        except:
            return False
    
    def format_symbol(self, coin: str) -> str:
        """Format symbol"""
        return f"{coin}/{settings.BASE_CURRENCY}"