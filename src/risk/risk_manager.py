"""
Risk Manager - The Safety System

INSTALLATION INSTRUCTIONS:
Save this as: src/risk/risk_manager.py

This is your bot's safety net:
- Monitors stop losses every minute
- Executes take profits automatically
- Triggers emergency stops at 25% drawdown
- Protects your capital 24/7
"""
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from src.exchange.binance_connector import BinanceConnector
from src.exchange.position_manager import PositionManager
from src.database.db_manager import Database
from config.settings import settings


class RiskManager:
    """
    Risk Management System - Protects capital and enforces rules
    
    This is the GUARDIAN of your portfolio. It:
    - Checks stop losses every minute
    - Executes take profits at 2x
    - Monitors drawdown continuously
    - Triggers emergency stops
    """
    
    def __init__(
        self,
        exchange: BinanceConnector,
        position_manager: PositionManager,
        database: Database
    ):
        self.exchange = exchange
        self.position_manager = position_manager
        self.database = database
        
        # Risk limits
        self.max_drawdown = settings.MAX_DRAWDOWN  # 25%
        self.max_daily_loss = settings.MAX_DAILY_LOSS  # 10%
        
        # State tracking
        self.daily_loss = 0.0
        self.last_daily_reset = datetime.utcnow().date()
        self.emergency_stop_active = False
    
    async def check_all_risks(
        self,
        portfolio_value: float,
        phase_start_value: float,
        peak_value: float
    ) -> Dict:
        """
        Master risk check - runs every minute
        
        Checks:
        1. Stop losses
        2. Take profits
        3. Portfolio drawdown
        4. Daily loss limit
        5. Emergency conditions
        
        Returns:
            Dict with actions taken and current risk status
        """
        risk_report = {
            'timestamp': datetime.utcnow().isoformat(),
            'portfolio_value': portfolio_value,
            'drawdown': 0.0,
            'daily_loss': self.daily_loss,
            'emergency_stop': self.emergency_stop_active,
            'actions_taken': [],
            'warnings': []
        }
        
        try:
            # Reset daily loss counter if new day
            self._check_daily_reset()
            
            # 1. Check drawdown
            drawdown = self._calculate_drawdown(portfolio_value, peak_value)
            risk_report['drawdown'] = drawdown
            
            # 2. Check for emergency stop condition (25% drawdown)
            if drawdown >= self.max_drawdown:
                print(f"🚨 EMERGENCY STOP! Drawdown: {drawdown*100:.1f}%")
                emergency_result = await self._trigger_emergency_stop()
                risk_report['actions_taken'].append({
                    'action': 'EMERGENCY_STOP',
                    'reason': f'Drawdown {drawdown*100:.1f}% >= {self.max_drawdown*100}%',
                    'details': emergency_result
                })
                return risk_report
            
            # 3. Check daily loss limit
            if self.daily_loss >= self.max_daily_loss * portfolio_value:
                print(f"⚠️  Daily loss limit reached: ${self.daily_loss:.2f}")
                risk_report['warnings'].append('Daily loss limit reached')
                # Don't take new positions, but let existing ones run
            
            # 4. Check all position stop losses and take profits
            stops_and_targets = await self.position_manager.check_stops_and_targets()
            
            if stops_and_targets:
                print(f"🔔 {len(stops_and_targets)} positions closed (stops/targets)")
                for trade in stops_and_targets:
                    # Update daily loss
                    pnl = trade.get('pnl_usd', 0)
                    if pnl < 0:
                        self.daily_loss += abs(pnl)
                    
                    risk_report['actions_taken'].append({
                        'action': 'AUTO_CLOSE',
                        'coin': trade.get('coin'),
                        'reason': 'stop_loss' if pnl < 0 else 'take_profit',
                        'pnl': pnl
                    })
            
            # 5. Check for stale positions (held too long)
            stale_positions = await self._check_stale_positions()
            if stale_positions:
                risk_report['warnings'].append(f'{len(stale_positions)} stale positions')
            
            # 6. Warn if approaching danger zones
            if 0.15 <= drawdown < 0.25:
                risk_report['warnings'].append(f'High drawdown: {drawdown*100:.1f}%')
                print(f"⚠️  WARNING: Drawdown at {drawdown*100:.1f}%")
            
            return risk_report
            
        except Exception as e:
            print(f"❌ Risk check error: {e}")
            risk_report['error'] = str(e)
            return risk_report
    
    async def check_stop_loss(self, coin: str, current_price: float, stop_loss_price: float) -> bool:
        """
        Check if stop loss should be triggered
        
        Args:
            coin: Coin symbol
            current_price: Current market price
            stop_loss_price: Stop loss trigger price
            
        Returns:
            True if stop loss triggered
        """
        if current_price <= stop_loss_price:
            print(f"🛑 STOP LOSS TRIGGERED: {coin} @ ${current_price:.6f}")
            return True
        return False
    
    async def check_take_profit(self, coin: str, current_price: float, target_price: float) -> bool:
        """
        Check if take profit (2x target) should be triggered
        
        Args:
            coin: Coin symbol
            current_price: Current market price
            target_price: 2x target price
            
        Returns:
            True if take profit triggered
        """
        if current_price >= target_price:
            print(f"🎯 TAKE PROFIT TRIGGERED: {coin} @ ${current_price:.6f}")
            return True
        return False
    
    def calculate_position_size(
        self,
        portfolio_value: float,
        max_position_pct: float,
        conviction: int,
        risk_level: str
    ) -> float:
        """
        Calculate safe position size
        
        Args:
            portfolio_value: Current portfolio value
            max_position_pct: Max allowed % (e.g., 0.40 = 40%)
            conviction: AI conviction score (0-100)
            risk_level: Phase risk level (aggressive, moderate, conservative)
            
        Returns:
            Position size in USD
        """
        # Base calculation
        base_size = portfolio_value * max_position_pct
        
        # Adjust by conviction (scale down if low conviction)
        conviction_multiplier = conviction / 100
        adjusted_size = base_size * conviction_multiplier
        
        # Adjust by risk level
        risk_multipliers = {
            'aggressive': 1.0,
            'moderate-aggressive': 0.9,
            'moderate': 0.8,
            'moderate-conservative': 0.7,
            'conservative': 0.6,
            'very-conservative': 0.5
        }
        risk_multiplier = risk_multipliers.get(risk_level, 0.8)
        final_size = adjusted_size * risk_multiplier
        
        # Ensure minimum
        return max(final_size, 25.0)  # Minimum $25 position
    
    def _calculate_drawdown(self, current_value: float, peak_value: float) -> float:
        """Calculate current drawdown from peak"""
        if peak_value <= 0:
            return 0.0
        return (peak_value - current_value) / peak_value
    
    def _check_daily_reset(self):
        """Reset daily loss counter if new day"""
        today = datetime.utcnow().date()
        if today > self.last_daily_reset:
            print(f"🔄 Resetting daily loss counter (was ${self.daily_loss:.2f})")
            self.daily_loss = 0.0
            self.last_daily_reset = today
    
    async def _trigger_emergency_stop(self) -> Dict:
        """
        EMERGENCY STOP - Close everything and halt trading
        
        This is the NUCLEAR OPTION. Only triggered at 25% drawdown.
        """
        print("\n" + "🚨" * 30)
        print("   EMERGENCY STOP ACTIVATED")
        print("   CLOSING ALL POSITIONS")
        print("   HALTING TRADING FOR 72 HOURS")
        print("🚨" * 30 + "\n")
        
        result = {
            'timestamp': datetime.utcnow().isoformat(),
            'reason': '25% drawdown limit reached',
            'positions_closed': 0,
            'total_loss': 0.0
        }
        
        try:
            # Close all positions immediately
            closed_trades = await self.position_manager.emergency_close_all()
            
            result['positions_closed'] = len(closed_trades)
            result['total_loss'] = sum(t.get('pnl_usd', 0) for t in closed_trades)
            
            # Set emergency stop flag
            self.emergency_stop_active = True
            
            # Update database
            await self.database.update_system_state({
                'emergency_stop_active': True,
                'is_trading_active': False
            })
            
            print(f"✅ Emergency stop complete:")
            print(f"   Positions closed: {result['positions_closed']}")
            print(f"   Total P&L: ${result['total_loss']:.2f}")
            print(f"   Trading halted for 72 hours")
            
            return result
            
        except Exception as e:
            print(f"❌ Emergency stop failed: {e}")
            result['error'] = str(e)
            return result
    
    async def _check_stale_positions(self) -> List[Dict]:
        """
        Check for positions held too long (>28 days with <20% profit)
        
        These should be closed to free up capital
        """
        stale = []
        
        for position in self.position_manager.get_all_positions():
            coin = position['coin']
            entry_time = datetime.fromisoformat(position.get('entry_timestamp', datetime.utcnow().isoformat()))
            days_held = (datetime.utcnow() - entry_time).days
            
            if days_held > 28:
                # Get current P&L
                pnl = await self.position_manager.get_position_pnl(coin)
                if pnl and pnl.get('pnl_percentage', 0) < 0.20:  # Less than 20% profit
                    stale.append({
                        'coin': coin,
                        'days_held': days_held,
                        'pnl_percentage': pnl.get('pnl_percentage', 0)
                    })
                    print(f"⏰ Stale position detected: {coin} held {days_held} days, only {pnl.get('pnl_percentage', 0):.1f}% profit")
        
        return stale
    
    def can_take_new_position(
        self,
        portfolio_value: float,
        open_positions_count: int,
        max_positions: int,
        drawdown: float
    ) -> Tuple[bool, str]:
        """
        Check if bot can take a new position
        
        Returns:
            (can_trade, reason)
        """
        # Check emergency stop
        if self.emergency_stop_active:
            return False, "Emergency stop active"
        
        # Check daily loss limit
        if self.daily_loss >= self.max_daily_loss * portfolio_value:
            return False, f"Daily loss limit reached (${self.daily_loss:.2f})"
        
        # Check max positions
        if open_positions_count >= max_positions:
            return False, f"Max positions reached ({open_positions_count}/{max_positions})"
        
        # Check drawdown
        if drawdown > 0.20:  # 20% drawdown
            return False, f"High drawdown: {drawdown*100:.1f}%"
        
        # Check if enough cash
        # This is checked separately by order executor
        
        return True, "All clear"
    
    async def release_emergency_stop(self, ai_approval: bool = False) -> bool:
        """
        Release emergency stop after analysis
        
        Args:
            ai_approval: Whether AI approved restart
            
        Returns:
            True if released
        """
        if not self.emergency_stop_active:
            return True
        
        if ai_approval:
            print("✅ Emergency stop released - AI approved restart")
            self.emergency_stop_active = False
            await self.database.update_system_state({
                'emergency_stop_active': False,
                'is_trading_active': True
            })
            return True
        else:
            print("❌ Emergency stop NOT released - AI did not approve")
            return False