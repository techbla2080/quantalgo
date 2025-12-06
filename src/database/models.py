"""
Data models for trading bot

INSTALLATION INSTRUCTIONS:
Save this as: src/database/models.py
"""
from dataclasses import dataclass
from typing import Optional, Dict
from datetime import datetime


@dataclass
class Trade:
    """Trade model"""
    id: Optional[int] = None
    timestamp: str = ""
    phase: int = 0
    action: str = ""  # BUY or SELL
    coin: str = ""
    entry_price: Optional[float] = None
    exit_price: Optional[float] = None
    quantity: float = 0.0
    position_size_usd: float = 0.0
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    pnl_percentage: Optional[float] = None
    pnl_usd: Optional[float] = None
    duration_seconds: Optional[int] = None
    reasoning: Optional[str] = None
    conviction_score: Optional[int] = None
    status: str = "open"  # open or closed
    portfolio_value_before: Optional[float] = None
    portfolio_value_after: Optional[float] = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'timestamp': self.timestamp or datetime.utcnow().isoformat(),
            'phase': self.phase,
            'action': self.action,
            'coin': self.coin,
            'entry_price': self.entry_price,
            'exit_price': self.exit_price,
            'quantity': self.quantity,
            'position_size_usd': self.position_size_usd,
            'stop_loss': self.stop_loss,
            'take_profit': self.take_profit,
            'pnl_percentage': self.pnl_percentage,
            'pnl_usd': self.pnl_usd,
            'duration_seconds': self.duration_seconds,
            'reasoning': self.reasoning,
            'conviction_score': self.conviction_score,
            'status': self.status,
            'portfolio_value_before': self.portfolio_value_before,
            'portfolio_value_after': self.portfolio_value_after
        }


@dataclass
class Decision:
    """AI Decision model"""
    timestamp: str = ""
    phase: int = 0
    portfolio_value: float = 0.0
    decision_type: str = ""
    coin: Optional[str] = None
    action: str = ""
    reasoning: str = ""
    conviction_score: Optional[int] = None
    market_sentiment: Optional[str] = None
    executed: bool = False
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'timestamp': self.timestamp or datetime.utcnow().isoformat(),
            'phase': self.phase,
            'portfolio_value': self.portfolio_value,
            'decision_type': self.decision_type,
            'coin': self.coin,
            'action': self.action,
            'reasoning': self.reasoning,
            'conviction_score': self.conviction_score,
            'market_sentiment': self.market_sentiment,
            'executed': self.executed
        }


@dataclass
class Position:
    """Open position model"""
    coin: str
    entry_price: float
    quantity: float
    entry_value: float
    stop_loss: float
    take_profit: float
    entry_timestamp: str
    conviction_score: int
    reasoning: str
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'coin': self.coin,
            'entry_price': self.entry_price,
            'quantity': self.quantity,
            'entry_value': self.entry_value,
            'stop_loss': self.stop_loss,
            'take_profit': self.take_profit,
            'entry_timestamp': self.entry_timestamp,
            'conviction_score': self.conviction_score,
            'reasoning': self.reasoning
        }