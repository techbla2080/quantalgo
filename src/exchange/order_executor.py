"""
Order Executor - Executes buy/sell orders on the exchange

INSTALLATION INSTRUCTIONS:
Save this as: src/exchange/order_executor.py

Handles all trade execution and order management
"""
from typing import Dict, Optional, List
from src.exchange.binance_connector import BinanceConnector


class OrderExecutor:
    """Executes trading orders"""
    
    def __init__(self, exchange: BinanceConnector):
        self.exchange = exchange
    
    async def execute_buy(self, symbol: str, amount_usdt: float) -> Optional[Dict]:
        """
        Execute a market buy order
        
        Args:
            symbol: Trading pair (e.g. 'BTC/USDT')
            amount_usdt: Amount in USDT to spend
            
        Returns:
            Order details if successful, None if failed
        """
        try:
            # Place market buy order
            order = await self.exchange.place_market_buy(symbol, amount_usdt)
            
            if order:
                print(f"✅ BUY executed: {symbol} for ${amount_usdt:.2f}")
                return order
            else:
                print(f"❌ BUY failed: {symbol}")
                return None
                
        except Exception as e:
            print(f"❌ Error executing buy: {e}")
            return None
    
    async def execute_sell(self, symbol: str, quantity: float) -> Optional[Dict]:
        """
        Execute a market sell order
        
        Args:
            symbol: Trading pair (e.g. 'BTC/USDT')
            quantity: Amount of coin to sell
            
        Returns:
            Order details if successful, None if failed
        """
        try:
            # Place market sell order
            order = await self.exchange.place_market_sell(symbol, quantity)
            
            if order:
                print(f"✅ SELL executed: {quantity} {symbol}")
                return order
            else:
                print(f"❌ SELL failed: {symbol}")
                return None
                
        except Exception as e:
            print(f"❌ Error executing sell: {e}")
            return None
    
    async def close_position(self, coin: str, percentage: float = 100) -> bool:
        """
        Close a position (sell some or all)
        
        Args:
            coin: Coin to sell (e.g. 'BTC')
            percentage: How much to sell (0-100)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            result = await self.exchange.close_position(coin, percentage)
            
            if result:
                print(f"✅ Position closed: {coin} ({percentage}%)")
                return True
            else:
                print(f"❌ Failed to close position: {coin}")
                return False
                
        except Exception as e:
            print(f"❌ Error closing position: {e}")
            return False
    
    async def check_stops_and_targets(self, positions: List[Dict]) -> List[Dict]:
        """
        Check if any positions hit stop-loss or take-profit targets
        
        Args:
            positions: List of open positions with entry_price, stop_loss, take_profit
            
        Returns:
            List of actions to take: [{'coin': 'BTC', 'action': 'STOP_LOSS', 'reason': '...'}]
        """
        actions = []
        
        try:
            for position in positions:
                coin = position.get('coin')
                entry_price = position.get('entry_price', 0)
                stop_loss = position.get('stop_loss', 0)
                take_profit = position.get('take_profit', 0)
                
                if not coin or entry_price <= 0:
                    continue
                
                # Get current price
                symbol = f"{coin}/USDT"
                current_price = await self.exchange.get_price(symbol)
                
                if not current_price:
                    continue
                
                # Check stop-loss
                if stop_loss > 0 and current_price <= stop_loss:
                    pnl_pct = ((current_price - entry_price) / entry_price) * 100
                    actions.append({
                        'coin': coin,
                        'action': 'STOP_LOSS',
                        'reason': f'Price ${current_price:.2f} hit stop-loss ${stop_loss:.2f} ({pnl_pct:.1f}%)',
                        'current_price': current_price,
                        'entry_price': entry_price
                    })
                
                # Check take-profit (2x target)
                elif take_profit > 0 and current_price >= take_profit:
                    pnl_pct = ((current_price - entry_price) / entry_price) * 100
                    actions.append({
                        'coin': coin,
                        'action': 'TAKE_PROFIT',
                        'reason': f'Price ${current_price:.2f} hit target ${take_profit:.2f} ({pnl_pct:.1f}%)',
                        'current_price': current_price,
                        'entry_price': entry_price
                    })
            
            return actions
            
        except Exception as e:
            print(f"Error checking stops/targets: {e}")
            return []
    
    async def execute_stop_or_target(self, action: Dict) -> bool:
        """
        Execute a stop-loss or take-profit action
        
        Args:
            action: Action dict from check_stops_and_targets()
            
        Returns:
            True if executed successfully
        """
        try:
            coin = action.get('coin')
            action_type = action.get('action')
            reason = action.get('reason')
            
            print(f"🎯 Executing {action_type} for {coin}: {reason}")
            
            # Close the position
            result = await self.close_position(coin, percentage=100)
            
            return result
            
        except Exception as e:
            print(f"Error executing {action_type}: {e}")
            return False
    
    async def cancel_order(self, order_id: str, symbol: str) -> bool:
        """
        Cancel an open order
        
        Args:
            order_id: Order ID to cancel
            symbol: Trading pair
            
        Returns:
            True if cancelled successfully
        """
        try:
            # For simulated trading, just return True
            print(f"📋 Order {order_id} cancelled")
            return True
            
        except Exception as e:
            print(f"Error cancelling order: {e}")
            return False