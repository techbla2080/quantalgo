"""
Portfolio tracking and performance metrics

INSTALLATION INSTRUCTIONS:
Save this as: src/database/portfolio_tracker.py
"""
from typing import Dict, List, Optional
from datetime import datetime


class PortfolioTracker:
    """Tracks portfolio state and calculates metrics"""
    
    def __init__(self):
        self.positions: Dict[str, Dict] = {}
        self.cash_balance: float = 0.0
        self.peak_value: float = 0.0
    
    def update_position(self, coin: str, position_data: Dict):
        """Update or add a position"""
        self.positions[coin] = position_data
    
    def remove_position(self, coin: str):
        """Remove a position"""
        if coin in self.positions:
            del self.positions[coin]
    
    def update_cash(self, amount: float):
        """Update cash balance"""
        self.cash_balance = amount
    
    def get_total_value(self) -> float:
        """Calculate total portfolio value"""
        positions_value = sum(p.get('current_value', 0) for p in self.positions.values())
        return self.cash_balance + positions_value
    
    def get_positions_value(self) -> float:
        """Get total value of all positions"""
        return sum(p.get('current_value', 0) for p in self.positions.values())
    
    def get_position_count(self) -> int:
        """Get number of open positions"""
        return len(self.positions)
    
    def get_position(self, coin: str) -> Optional[Dict]:
        """Get specific position"""
        return self.positions.get(coin)
    
    def get_all_positions(self) -> List[Dict]:
        """Get all positions"""
        return [
            {
                'coin': coin,
                **data
            }
            for coin, data in self.positions.items()
        ]
    
    def calculate_drawdown(self, phase_start_value: float) -> float:
        """Calculate drawdown from peak"""
        current_value = self.get_total_value()
        
        # Update peak
        if current_value > self.peak_value:
            self.peak_value = current_value
        
        # Calculate drawdown
        if self.peak_value > 0:
            drawdown = (self.peak_value - current_value) / self.peak_value
            return drawdown
        return 0.0
    
    def get_position_pnl(self, coin: str, current_price: float) -> Dict:
        """Calculate P&L for a position"""
        position = self.get_position(coin)
        if not position:
            return {'pnl_usd': 0.0, 'pnl_percentage': 0.0}
        
        entry_price = position.get('entry_price', 0)
        quantity = position.get('quantity', 0)
        
        if entry_price == 0:
            return {'pnl_usd': 0.0, 'pnl_percentage': 0.0}
        
        entry_value = entry_price * quantity
        current_value = current_price * quantity
        
        pnl_usd = current_value - entry_value
        pnl_percentage = (pnl_usd / entry_value) if entry_value > 0 else 0.0
        
        return {
            'pnl_usd': pnl_usd,
            'pnl_percentage': pnl_percentage,
            'entry_value': entry_value,
            'current_value': current_value
        }
    
    def create_snapshot(self, phase: int, phase_start_value: float) -> Dict:
        """Create portfolio snapshot for database"""
        total_value = self.get_total_value()
        drawdown = self.calculate_drawdown(phase_start_value)
        
        return {
            'timestamp': datetime.utcnow().isoformat(),
            'phase': phase,
            'total_value': total_value,
            'cash_balance': self.cash_balance,
            'positions_value': self.get_positions_value(),
            'num_positions': self.get_position_count(),
            'daily_pnl': None,
            'phase_start_value': phase_start_value,
            'peak_value': self.peak_value,
            'drawdown_percentage': drawdown
        }
    
    def reset_peak(self, new_peak: float):
        """Reset peak value (when starting new phase)"""
        self.peak_value = new_peak