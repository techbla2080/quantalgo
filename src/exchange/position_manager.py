"""
Position Manager - Tracks and manages open positions

INSTALLATION INSTRUCTIONS:
Save this as: src/exchange/position_manager.py

This monitors open positions and handles:
- Stop loss monitoring
- Take profit monitoring  
- Position updates
- Emergency exits
"""
from typing import Dict, List, Optional
from datetime import datetime
from src.exchange.binance_connector import BinanceConnector
from src.exchange.order_executor import OrderExecutor


class PositionManager:
    """Manages open positions and executes stops/targets"""
    
    def __init__(self, exchange: BinanceConnector, executor: OrderExecutor):
        self.exchange = exchange
        self.executor = executor
        self.positions: Dict[str, Dict] = {}  # coin -> position data
    
    def add_position(self, coin: str, position_data: Dict):
        """
        Add/update a position
        
        position_data should include:
        - entry_price
        - quantity
        - stop_loss
        - take_profit
        - entry_timestamp
        - conviction_score
        - reasoning
        """
        self.positions[coin] = position_data
        print(f"📊 Position added: {coin}")
    
    def remove_position(self, coin: str):
        """Remove a position (after closing)"""
        if coin in self.positions:
            del self.positions[coin]
            print(f"📊 Position removed: {coin}")
    
    def get_position(self, coin: str) -> Optional[Dict]:
        """Get position data"""
        return self.positions.get(coin)
    
    def get_all_positions(self) -> List[Dict]:
        """Get all positions"""
        return [
            {'coin': coin, **data}
            for coin, data in self.positions.items()
        ]
    
    def get_position_count(self) -> int:
        """Get number of open positions"""
        return len(self.positions)
    
    async def check_stops_and_targets(self) -> List[Dict]:
        """
        Check all positions for stop loss or take profit hits
        
        Returns list of executed trades
        """
        executed_trades = []
        
        for coin, position in list(self.positions.items()):
            symbol = self.exchange.format_symbol(coin)
            current_price = await self.exchange.get_price(symbol)
            
            if not current_price:
                continue
            
            entry_price = position.get('entry_price', 0)
            stop_loss = position.get('stop_loss', 0)
            take_profit = position.get('take_profit', 0)
            quantity = position.get('quantity', 0)
            
            # Check stop loss
            if current_price <= stop_loss:
                print(f"🛑 STOP LOSS HIT: {coin} @ ${current_price:.6f} (stop: ${stop_loss:.6f})")
                
                trade = await self.executor.execute_sell(
                    coin=coin,
                    quantity=quantity,
                    percentage=100,
                    reasoning=f"Stop loss hit at ${current_price:.6f}"
                )
                
                if trade:
                    # Calculate P&L
                    trade['entry_price'] = entry_price
                    trade['pnl_percentage'] = ((current_price - entry_price) / entry_price) * 100
                    trade['pnl_usd'] = (current_price - entry_price) * quantity
                    
                    executed_trades.append(trade)
                    self.remove_position(coin)
            
            # Check take profit (2x target)
            elif current_price >= take_profit:
                print(f"🎯 TAKE PROFIT HIT: {coin} @ ${current_price:.6f} (target: ${take_profit:.6f})")
                
                # Sell 80%, keep 20% running
                trade = await self.executor.execute_partial_sell(
                    coin=coin,
                    quantity=quantity,
                    target_price=take_profit,
                    reasoning=f"2x target hit at ${current_price:.6f}, selling 80%"
                )
                
                if trade:
                    # Calculate P&L for the 80% sold
                    sold_quantity = quantity * 0.8
                    trade['entry_price'] = entry_price
                    trade['pnl_percentage'] = ((current_price - entry_price) / entry_price) * 100
                    trade['pnl_usd'] = (current_price - entry_price) * sold_quantity
                    
                    executed_trades.append(trade)
                    
                    # Update position (keep 20%)
                    position['quantity'] = quantity * 0.2
                    position['take_profit'] = current_price * 1.5  # New target: +50% from here
                    print(f"   Keeping 20% ({position['quantity']}) with new target: ${position['take_profit']:.6f}")
        
        return executed_trades
    
    async def get_position_pnl(self, coin: str) -> Optional[Dict]:
        """
        Calculate current P&L for a position
        
        Returns P&L in USD and percentage
        """
        position = self.get_position(coin)
        if not position:
            return None
        
        symbol = self.exchange.format_symbol(coin)
        current_price = await self.exchange.get_price(symbol)
        
        if not current_price:
            return None
        
        entry_price = position.get('entry_price', 0)
        quantity = position.get('quantity', 0)
        
        entry_value = entry_price * quantity
        current_value = current_price * quantity
        
        pnl_usd = current_value - entry_value
        pnl_percentage = ((current_price - entry_price) / entry_price) * 100
        
        return {
            'coin': coin,
            'entry_price': entry_price,
            'current_price': current_price,
            'quantity': quantity,
            'entry_value': entry_value,
            'current_value': current_value,
            'pnl_usd': pnl_usd,
            'pnl_percentage': pnl_percentage,
            'stop_loss': position.get('stop_loss', 0),
            'take_profit': position.get('take_profit', 0)
        }
    
    async def get_all_positions_pnl(self) -> List[Dict]:
        """Get P&L for all positions"""
        pnls = []
        
        for coin in self.positions.keys():
            pnl = await self.get_position_pnl(coin)
            if pnl:
                pnls.append(pnl)
        
        return pnls
    
    async def close_position(self, coin: str, percentage: float = 100, reasoning: str = "") -> Optional[Dict]:
        """
        Close a position manually
        
        Args:
            coin: Coin to close
            percentage: How much to close (default 100%)
            reasoning: Why closing
        """
        position = self.get_position(coin)
        if not position:
            print(f"No position found for {coin}")
            return None
        
        quantity = position.get('quantity', 0)
        
        trade = await self.executor.execute_sell(
            coin=coin,
            quantity=quantity,
            percentage=percentage,
            reasoning=reasoning
        )
        
        if trade and percentage == 100:
            self.remove_position(coin)
        elif trade:
            # Update remaining quantity
            position['quantity'] = quantity * (1 - percentage/100)
        
        return trade
    
    async def emergency_close_all(self) -> List[Dict]:
        """
        Emergency: Close ALL positions immediately
        
        Used when 25% drawdown hit or market crash detected
        """
        print("🚨 EMERGENCY: CLOSING ALL POSITIONS")
        
        executed_trades = []
        
        for coin in list(self.positions.keys()):
            trade = await self.close_position(
                coin=coin,
                percentage=100,
                reasoning="Emergency stop - closing all positions"
            )
            
            if trade:
                executed_trades.append(trade)
        
        self.positions.clear()
        
        print(f"✅ Emergency close complete: {len(executed_trades)} positions closed")
        return executed_trades