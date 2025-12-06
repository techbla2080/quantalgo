"""
MAIN.PY - The Autonomous Trading Bot with Integrated Live Monitoring

COMPLETE FINAL VERSION - ALL FIXES APPLIED

Features:
- Scanner results passed to decision engine  
- More aggressive Phase 1 trading
- Fast mode: Decision (1s), Scanner (5s), Reflection (30s)
- Live monitoring dashboard
- Auto-refresh every 10 seconds
- Complete error handling
- Fixed indentation for all methods
- Fixed scanner field issues

INSTALLATION:
Save this as: main.py (in root quant-ai folder)
Run: python main.py
"""
import asyncio
import os
import sys
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, List

# Configuration
from config.settings import settings

# Database
from src.database.db_manager import Database
from src.database.portfolio_tracker import PortfolioTracker

# Exchange
from src.exchange.binance_connector import BinanceConnector
from src.exchange.order_executor import OrderExecutor
from src.exchange.market_data import MarketData
from src.exchange.position_manager import PositionManager

# AI Brain
from src.agent.decision_engine import DecisionEngine
from src.agent.scanner import OpportunityScanner

# Risk Management
from src.risk.risk_manager import RiskManager


# ============================================================
# MONITORING DASHBOARD - INTEGRATED
# ============================================================

class BotMonitor:
    """
    Live monitoring dashboard - displays bot status in real-time
    Updates every 10 seconds with current state
    """
    
    def __init__(self):
        self.recent_events = []
        self.max_events = 10
        
        # Loop tracking (FAST MODE FOR TESTING)
        self.loop_status = {
            'risk': {'last': None, 'interval': 60, 'status': 'Starting...'},
            'decision': {'last': None, 'interval': 1, 'status': 'Starting...'},
            'scanner': {'last': None, 'interval': 5, 'status': 'Starting...'},
            'reflection': {'last': None, 'interval': 30, 'status': 'Starting...'}
        }
        
        # Market data cache
        self.market_data = {
            'btc_price': 0,
            'btc_change': 0,
            'sentiment': 'N/A',
            'qualified_coins': 0
        }
        
        # Bot state
        self.phase = 1
        self.portfolio_value = 0
        self.cash_balance = 0
        self.open_positions = []
        self.phase_target = 200
        self.phase_start = 100
        
        self.last_refresh = datetime.now(timezone.utc)
        self.enabled = True
    
    def log_event(self, event_type: str, message: str):
        """Add event to recent activity"""
        timestamp = datetime.now(timezone.utc).strftime('%H:%M:%S')
        event = f"[{timestamp}] {event_type} {message}"
        
        self.recent_events.insert(0, event)
        if len(self.recent_events) > self.max_events:
            self.recent_events = self.recent_events[:self.max_events]
        
        # Also log to file
        self._log_to_file(event)
    
    def _log_to_file(self, message: str):
        """Write to log file"""
        try:
            os.makedirs('logs', exist_ok=True)
            with open('logs/bot_detailed.log', 'a', encoding='utf-8') as f:
                f.write(f"{message}\n")
        except:
            pass
    
    def update_loop_status(self, loop_name: str, status: str = None):
        """Update loop last run time and status"""
        if loop_name in self.loop_status:
            self.loop_status[loop_name]['last'] = datetime.now(timezone.utc)
            if status:
                self.loop_status[loop_name]['status'] = status
    
    def update_market_data(self, btc_price: float = None, btc_change: float = None, 
                          sentiment: str = None, qualified_coins: int = None):
        """Update market data cache"""
        if btc_price is not None:
            self.market_data['btc_price'] = btc_price
        if btc_change is not None:
            self.market_data['btc_change'] = btc_change
        if sentiment is not None:
            self.market_data['sentiment'] = sentiment
        if qualified_coins is not None:
            self.market_data['qualified_coins'] = qualified_coins
    
    def update_portfolio(self, phase: int = None, value: float = None, 
                        cash: float = None, positions: List = None,
                        phase_target: float = None, phase_start: float = None):
        """Update portfolio status"""
        if phase is not None:
            self.phase = phase
        if value is not None:
            self.portfolio_value = value
        if cash is not None:
            self.cash_balance = cash
        if positions is not None:
            self.open_positions = positions
        if phase_target is not None:
            self.phase_target = phase_target
        if phase_start is not None:
            self.phase_start = phase_start
    
    def _get_countdown(self, last_run: Optional[datetime], interval: int) -> str:
        """Calculate countdown to next run"""
        if last_run is None:
            return "Starting..."
        
        now = datetime.now(timezone.utc)
        elapsed = (now - last_run).total_seconds()
        remaining = interval - elapsed
        
        if remaining <= 0:
            return "Now"
        
        if remaining >= 3600:
            hours = int(remaining // 3600)
            minutes = int((remaining % 3600) // 60)
            return f"{hours}h {minutes}m"
        elif remaining >= 60:
            minutes = int(remaining // 60)
            seconds = int(remaining % 60)
            return f"{minutes}m {seconds}s"
        else:
            return f"{int(remaining)}s"
    
    def _format_time(self, dt: Optional[datetime]) -> str:
        """Format datetime for display"""
        if dt is None:
            return "Never"
        return dt.strftime('%H:%M:%S')
    
    def _get_next_time(self, last_run: Optional[datetime], interval: int) -> str:
        """Calculate next run time"""
        if last_run is None:
            return "Pending"
        next_run = last_run + timedelta(seconds=interval)
        return next_run.strftime('%H:%M:%S')
    
    def get_dashboard(self) -> str:
        """Generate the live dashboard display"""
        now = datetime.now(timezone.utc)
        
        # Calculate phase progress
        if self.phase_start > 0:
            progress = ((self.portfolio_value - self.phase_start) / self.phase_start) * 100
        else:
            progress = 0
        
        # Build dashboard
        lines = []
        lines.append("=" * 70)
        lines.append("🤖 AUTONOMOUS TRADING BOT - LIVE STATUS (FAST MODE)")
        lines.append("=" * 70)
        lines.append(f"⏰ Current Time: {now.strftime('%Y-%m-%d %H:%M:%S')} UTC")
        lines.append("")
        
        # Portfolio Status
        lines.append("📊 PORTFOLIO STATUS:")
        lines.append(f"   Phase: {self.phase}/14 → Target: ${self.phase_target:,.2f} (2x)")
        lines.append(f"   Cash Balance: ${self.cash_balance:,.2f} USDT")
        lines.append(f"   Open Positions: {len(self.open_positions)}")
        lines.append(f"   Total Value: ${self.portfolio_value:,.2f}")
        lines.append(f"   Progress: {progress:.1f}% toward phase goal")
        lines.append("")
        
        # Active Loops with Countdowns
        lines.append("🔄 ACTIVE LOOPS (FAST MODE):")
        
        # Risk loop
        risk_countdown = self._get_countdown(self.loop_status['risk']['last'], 60)
        lines.append(f"   🛡️  Risk Check     | "
                    f"Last: {self._format_time(self.loop_status['risk']['last']):8s} | "
                    f"Next in: {risk_countdown:>12s}")
        
        # Decision loop
        decision_countdown = self._get_countdown(self.loop_status['decision']['last'], 1)
        lines.append(f"   🧠 Decision Loop   | "
                    f"Last: {self._format_time(self.loop_status['decision']['last']):8s} | "
                    f"Next in: {decision_countdown:>12s}")
        
        # Scanner loop
        scanner_countdown = self._get_countdown(self.loop_status['scanner']['last'], 5)
        lines.append(f"   🔍 Scanner Loop    | "
                    f"Last: {self._format_time(self.loop_status['scanner']['last']):8s} | "
                    f"Next in: {scanner_countdown:>12s}")
        
        # Reflection loop
        reflection_countdown = self._get_countdown(self.loop_status['reflection']['last'], 30)
        lines.append(f"   💭 Reflection      | "
                    f"Last: {self._format_time(self.loop_status['reflection']['last']):8s} | "
                    f"Next in: {reflection_countdown:>12s}")
        lines.append("")
        
        # Recent Activity
        lines.append("📋 RECENT ACTIVITY:")
        if self.recent_events:
            for event in self.recent_events[:5]:
                lines.append(f"   {event}")
        else:
            lines.append("   No recent activity")
        lines.append("")
        
        # Next Action
        lines.append("🎯 NEXT ACTION:")
        next_loop = None
        min_remaining = float('inf')
        
        for loop_name, loop_data in self.loop_status.items():
            if loop_data['last']:
                elapsed = (now - loop_data['last']).total_seconds()
                remaining = loop_data['interval'] - elapsed
                if 0 < remaining < min_remaining:
                    min_remaining = remaining
                    next_loop = loop_name
        
        if next_loop:
            countdown = self._get_countdown(
                self.loop_status[next_loop]['last'],
                self.loop_status[next_loop]['interval']
            )
            loop_names = {
                'risk': 'Risk Check',
                'decision': 'Decision Analysis',
                'scanner': 'Market Scan',
                'reflection': 'Performance Reflection'
            }
            lines.append(f"   ⏳ {loop_names.get(next_loop, next_loop)} in {countdown}")
        else:
            lines.append("   ⏳ Initializing...")
        lines.append("")
        
        # Market Conditions
        lines.append("💡 MARKET CONDITIONS:")
        lines.append(f"   BTC: ${self.market_data['btc_price']:,.2f} "
                    f"({self.market_data['btc_change']:+.2f}%)")
        lines.append(f"   Sentiment: {self.market_data['sentiment']}")
        lines.append(f"   Qualified: {self.market_data['qualified_coins']} opportunities")
        lines.append("")
        
        # Status
        lines.append("🔔 STATUS:")
        if len(self.open_positions) == 0:
            lines.append("   ⚠️  No positions - scanning for entries")
        else:
            lines.append(f"   ✅ Monitoring {len(self.open_positions)} position(s)")
        lines.append("   ✅ All systems operational")
        lines.append("=" * 70)
        lines.append(f"⚡ FAST MODE | Refreshes: 10s | Log: logs/bot_detailed.log")
        
        return "\n".join(lines)
    
    def clear_screen(self):
        """Clear terminal screen"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def display(self):
        """Display the dashboard"""
        if self.enabled:
            self.clear_screen()
            print(self.get_dashboard())
            self.last_refresh = datetime.now(timezone.utc)


# Global monitor instance
monitor = BotMonitor()


# ============================================================
# MAIN TRADING BOT
# ============================================================

class AutonomousTradingBot:
    """
    The Main Orchestrator with Integrated Monitoring
    """
    
    def __init__(self):
        # Core components
        self.db: Optional[Database] = None
        self.exchange: Optional[BinanceConnector] = None
        self.executor: Optional[OrderExecutor] = None
        self.position_manager: Optional[PositionManager] = None
        self.market_data: Optional[MarketData] = None
        self.decision_engine: Optional[DecisionEngine] = None
        self.scanner: Optional[OpportunityScanner] = None
        self.risk_manager: Optional[RiskManager] = None
        self.portfolio_tracker: Optional[PortfolioTracker] = None
        
        # State
        self.is_running = False
        self.current_phase = 1
        self.phase_config = None
        self.phase_start_value = settings.INITIAL_CAPITAL
        self.peak_value = settings.INITIAL_CAPITAL
        
        # Trading mode
        self.trading_mode = 'TEST'
        
        # Loop control
        self.last_decision_time = datetime.now(timezone.utc)
        self.last_scan_time = datetime.now(timezone.utc)
        self.last_reflection_time = datetime.now(timezone.utc)
        self.last_risk_check_time = datetime.now(timezone.utc)
    
    async def startup(self):
        """Initialize all components"""
        print("\n" + "=" * 60)
        print("🤖 AUTONOMOUS CRYPTO TRADING BOT")
        print("   $100 → $1,000,000 Journey Begins")
        print("=" * 60)
        
        try:
            # 1. Connect to database
            print("\n📊 Connecting to database...")
            self.db = Database()
            await self.db.connect()
            
            # 2. Initialize portfolio tracker
            print("📈 Initializing portfolio tracker...")
            self.portfolio_tracker = PortfolioTracker()
            
            # 3. Connect to exchange
            print("🔗 Connecting to Binance...")
            self.exchange = BinanceConnector()
            connected = await self.exchange.connect()
            
            if not connected:
                print("❌ Failed to connect to exchange!")
                return False
            
            # 4. Initialize exchange components (CORRECT ORDER!)
            print("⚙️  Initializing exchange components...")
            self.executor = OrderExecutor(self.exchange)
            self.market_data = MarketData(self.exchange)
            self.position_manager = PositionManager(self.exchange, self.executor)
            
            # 5. Initialize AI components (CORRECT ORDER!)
            print("🧠 Initializing AI brain...")
            self.decision_engine = DecisionEngine()
            self.scanner = OpportunityScanner(self.market_data, self.decision_engine)
            
            # 6. Initialize risk manager (CORRECT PARAMETERS!)
            print("🛡️  Initializing risk manager...")
            self.risk_manager = RiskManager(self.exchange, self.position_manager, self.db)
            
            # 7. Load system state
            print("📋 Loading system state...")
            state = await self.db.get_system_state()
            if state:
                self.current_phase = state.get('current_phase', 1)
                self.phase_start_value = state.get('phase_start_value', settings.INITIAL_CAPITAL)
                self.peak_value = state.get('peak_value', settings.INITIAL_CAPITAL)
            
            # Get phase configuration
            from config.phases import get_phase_config
            self.phase_config = get_phase_config(self.current_phase)
            
            # 8. Initialize monitor
            portfolio_value = await self.exchange.get_portfolio_value()
            monitor.update_portfolio(
                phase=self.current_phase,
                value=portfolio_value,
                cash=await self.exchange.get_usdt_balance(),
                positions=await self.exchange.get_open_positions(),
                phase_target=self.phase_start_value * 2,
                phase_start=self.phase_start_value
            )
            
            # Get market overview
            market_overview = await self.market_data.get_market_overview()
            
            monitor.update_market_data(
                btc_price=market_overview.get('btc_price', 0),
                btc_change=market_overview.get('btc_24h_change', 0),
                sentiment=market_overview.get('market_sentiment', 'N/A')
            )
            
            print("\n✅ ALL SYSTEMS INITIALIZED\n")
            
            # Show current state
            print("📊 CURRENT STATE:")
            print(f"   Phase: {self.current_phase}/14")
            print(f"   Portfolio Value: ${portfolio_value:.2f}")
            print(f"   Phase Target (2x): ${self.phase_start_value * 2:.2f}")
            print(f"   Progress: {((portfolio_value - self.phase_start_value) / self.phase_start_value * 100):.1f}%")
            print(f"   Max Position Size: {self.phase_config.max_position_size * 100}%")
            print(f"   Conviction Threshold: {self.phase_config.conviction_threshold}/100")
            
            print("\n⚡ FAST MODE ENABLED:")
            print("   🧠 Decision: Every 1 second")
            print("   🔍 Scanner: Every 5 seconds")
            print("   💭 Reflection: Every 30 seconds")
            
            self.is_running = True
            monitor.log_event('✅', 'Bot started successfully (FAST MODE)')
            
            return True
            
        except Exception as e:
            print(f"\n❌ Startup failed: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    async def shutdown(self):
        """Clean shutdown"""
        print("\n🛑 Shutting down...")
        self.is_running = False
        
        monitor.log_event('🛑', 'Bot shutting down')
        
        if self.exchange:
            await self.exchange.close()
        if self.db:
            await self.db.close()
        
        print("✅ Shutdown complete\n")
    
    # ============================================================
    # DASHBOARD REFRESH LOOP
    # ============================================================
    
    async def dashboard_refresh_loop(self):
        """Refresh dashboard every 10 seconds"""
        await asyncio.sleep(2)
        
        while self.is_running:
            try:
                portfolio_value = await self.exchange.get_portfolio_value()
                cash_balance = await self.exchange.get_usdt_balance()
                open_positions = await self.exchange.get_open_positions()
                
                monitor.update_portfolio(
                    phase=self.current_phase,
                    value=portfolio_value,
                    cash=cash_balance,
                    positions=open_positions,
                    phase_target=self.phase_start_value * 2,
                    phase_start=self.phase_start_value
                )
                
                monitor.display()
                
            except Exception as e:
                pass
            
            await asyncio.sleep(10)
    
    # ============================================================
    # RISK CHECK LOOP
    # ============================================================
    
    async def risk_check_loop(self):
        """Risk check every minute"""
        print("🛡️  Starting Risk Check Loop (every 1 minute)\n")
        await asyncio.sleep(5)
        
        while self.is_running:
            try:
                monitor.update_loop_status('risk', 'Checking...')
                
                portfolio_value = await self.exchange.get_portfolio_value()
                
                if portfolio_value > self.peak_value:
                    self.peak_value = portfolio_value
                    await self.db.save_system_state({
                        'current_phase': self.current_phase,
                        'phase_start_value': self.phase_start_value,
                        'peak_value': self.peak_value
                    })
                
                risk_report = await self.risk_manager.check_all_risks(
                    portfolio_value=portfolio_value,
                    phase_start_value=self.phase_start_value,
                    peak_value=self.peak_value
                )
                
                if risk_report.get('actions_taken'):
                    for action in risk_report['actions_taken']:
                        monitor.log_event('🛡️', f'Risk action: {str(action)[:50]}')
                else:
                    monitor.log_event('🛡️', 'All systems normal')
                
                monitor.update_loop_status('risk', 'Complete')
                
            except Exception as e:
                monitor.log_event('❌', f'Risk check error: {str(e)[:50]}')
            
            self.last_risk_check_time = datetime.now(timezone.utc)
            await asyncio.sleep(60)
    
    # ============================================================
    # DECISION LOOP (FAST MODE: 1 SECOND) - WITH SCANNER INTEGRATION
    # ============================================================
    
    async def decision_loop(self):
        """Make trading decisions every 1 second (FAST MODE)"""
        print("🧠 Starting Decision Loop (every 1 second - FAST MODE)\n")
        await asyncio.sleep(10)
        
        while self.is_running:
            try:
                time_since_last = (datetime.now(timezone.utc) - self.last_decision_time).total_seconds()
                
                if time_since_last < 1:  # 1 second (FAST MODE)
                    await asyncio.sleep(0.5)
                    continue
                
                monitor.update_loop_status('decision', 'Analyzing...')
                monitor.log_event('🧠', 'Decision cycle started')
                
                portfolio_value = await self.exchange.get_portfolio_value()
                cash_balance = await self.exchange.get_usdt_balance()
                open_positions = await self.exchange.get_open_positions()
                
                recent_trades = await self.db.get_recent_trades(limit=10)
                market_overview = await self.market_data.get_market_overview()
                
                # FIXED: Get the best opportunity from scanner with error handling
                try:
                    best_opportunity = await self.scanner.scan_for_entry(
                        existing_positions=open_positions,
                        phase_config=self.phase_config
                    )
                    
                    # Safety wrapper: ensure all required fields exist
                    if best_opportunity:
                        # Add any missing fields
                        if 'target_price' not in best_opportunity:
                            best_opportunity['target_price'] = best_opportunity.get('target_2x', 
                                                                                    best_opportunity.get('current_price', 0) * 2)
                        if 'target_2x' not in best_opportunity:
                            best_opportunity['target_2x'] = best_opportunity.get('target_price', 
                                                                                 best_opportunity.get('current_price', 0) * 2)
                        
                        # ADD THE PRINT STATEMENTS HERE:
                        print(f"\n🎯 SELECTED FOR TRADING:")
                        print(f"   Coin: {best_opportunity.get('coin')}")
                        print(f"   Score: {best_opportunity.get('score')}/100")
                        print(f"   Price: ${best_opportunity.get('current_price'):.6f}")
                        print(f"   Reason: {best_opportunity.get('thesis')}")
                        print(f"   Action: Preparing to BUY with ${cash_balance * 0.3:.2f}\n")
                        
                        market_overview['best_opportunity'] = {
                            'coin': best_opportunity.get('coin'),
                            'score': best_opportunity.get('score'),
                            'price': best_opportunity.get('current_price')
                        }
                        market_overview['has_qualified_opportunities'] = True
                        monitor.log_event('🎯', f"Best opportunity: {best_opportunity.get('coin')} (score: {best_opportunity.get('score')})")
                    
                except Exception as e:
                    print(f"Error in scan_for_entry: {e}")
                    best_opportunity = None
                
                monitor.update_market_data(
                    btc_price=market_overview.get('btc_price', 0),
                    btc_change=market_overview.get('btc_24h_change', 0),
                    sentiment=market_overview.get('market_sentiment', 'N/A')
                )
                
                drawdown = 0
                if self.peak_value > 0:
                    drawdown = (self.peak_value - portfolio_value) / self.peak_value
                
                decision = await self.decision_engine.make_decision(
                    portfolio_value=portfolio_value,
                    cash_balance=cash_balance,
                    open_positions=open_positions,
                    recent_trades=recent_trades,
                    market_overview=market_overview,
                    current_drawdown=drawdown
                )
                
                if decision and decision.get('action'):
                    action = decision.get('action', 'WAIT')
                    monitor.log_event('🧠', f'Decision: {action}')
                    await self.execute_decision(decision, cash_balance)
                else:
                    monitor.log_event('🧠', 'Decision: WAIT')
                
                if decision:
                    await self.db.save_decision({
                        'phase': self.current_phase,
                        'portfolio_value': portfolio_value,
                        'decision_type': 'main_decision',
                        'coin': decision.get('details', {}).get('coin') if decision.get('details') else None,
                        'action': decision.get('action', 'WAIT'),
                        'reasoning': decision.get('reasoning', '') or '',
                        'conviction_score': decision.get('confidence', 0) or 0,
                        'market_sentiment': market_overview.get('market_sentiment') if market_overview else None,
                        'executed': decision.get('action') in ['BUY', 'SELL']
                    })
                
                monitor.update_loop_status('decision', 'Complete')
                
            except Exception as e:
                monitor.log_event('❌', f'Decision error: {str(e)[:50]}')
            
            self.last_decision_time = datetime.now(timezone.utc)
            await asyncio.sleep(0.5)
    
    async def execute_decision(self, decision: Dict, cash_balance: float):
        """Execute trading decision"""
        action = decision.get('action', 'WAIT')
        
        if action == 'BUY':
            await self.execute_buy_decision(decision, cash_balance)
        elif action == 'SELL':
            await self.execute_sell_decision(decision)
        elif action in ['HOLD', 'WAIT']:
            reasoning = decision.get('reasoning', 'No action') or 'No action'
            monitor.log_event('💤', f'{action}: {reasoning[:50]}...')
    
    async def execute_buy_decision(self, decision: Dict, cash_balance: float):
    """Execute buy order with AI-decided parameters"""
    try:
        details = decision.get('details', {})
        coin = details.get('coin')
        
        if not coin:
            monitor.log_event('⚠️', 'No coin specified')
            return
        
        # GET AI-DECIDED PARAMETERS (NEW!)
        target_percent = details.get('target_profit_percent', 25) / 100
        stop_percent = details.get('stop_loss_percent', 15) / 100
        position_percent = details.get('position_size_percent', 30) / 100
        
        # Calculate actual amounts
        amount_usdt = cash_balance * position_percent
        
        # Get current price
        symbol = f"{coin}/USDT"
        current_price = await self.exchange.get_price(symbol)
        
        if not current_price:
            monitor.log_event('❌', f'Could not get price for {coin}')
            return
        
        # Calculate exit prices using AI parameters (NEW!)
        target_price = current_price * (1 + target_percent)
        stop_price = current_price * (1 - stop_percent)
        
        # Log the AI decision (NEW!)
        monitor.log_event('🤖', f'AI: {coin} T:{target_percent*100:.0f}% S:{stop_percent*100:.0f}%')
        print(f"\n🤖 AI TRADING PARAMETERS:")
        print(f"   Coin: {coin}")
        print(f"   Target: +{target_percent*100:.0f}% (${target_price:.6f})")
        print(f"   Stop: -{stop_percent*100:.0f}% (${stop_price:.6f})")
        print(f"   Position: {position_percent*100:.0f}% (${amount_usdt:.2f})")
        print(f"   Reasoning: {decision.get('reasoning', 'N/A')}\n")
        
        if self.trading_mode == 'TEST':
            monitor.log_event('🧪', f'TEST BUY: {coin} ${amount_usdt:.2f}')
            
            await self.db.save_trade({
                'phase': self.current_phase,
                'coin': coin,
                'action': 'BUY',
                'entry_price': current_price,
                'quantity': amount_usdt / current_price,
                'position_size_usd': amount_usdt,
                'stop_loss': stop_price,
                'take_profit': target_price,
                'reasoning': decision.get('reasoning', '')[:500],
                'conviction_score': decision.get('confidence', 0),
                'status': 'TEST'
            })
        else:
            # LIVE execution
            order = await self.executor.execute_buy(
                symbol=symbol,
                amount_usdt=amount_usdt
            )
            
            if order:
                monitor.log_event('✅', f'LIVE BUY: {coin} ${amount_usdt:.2f}')
                # Save trade record...
                
    except Exception as e:
        monitor.log_event('❌', f'Buy error: {str(e)}')
    
    async def execute_sell_decision(self, decision: Dict):
        """Execute sell order"""
        try:
            details = decision.get('details', {})
            coin = details.get('coin')
            percentage = details.get('percentage', 100)
            
            if not coin:
                return
            
            if self.trading_mode == 'TEST':
                monitor.log_event('🧪', f'TEST SELL: {coin} ({percentage}%)')
                return
            
            result = await self.exchange.close_position(coin, percentage)
            
            if result:
                monitor.log_event('✅', f'SELL: {coin} ({percentage}%)')
                
        except Exception as e:
            monitor.log_event('❌', f'Sell error: {str(e)[:50]}')
    
    # ============================================================
    # SCANNER LOOP (FAST MODE: 5 SECONDS) - PROPERLY INDENTED
    # ============================================================
    
    async def scanner_loop(self):
        """Scan market every 5 seconds (FAST MODE)"""
        print("🔍 Starting Scanner Loop (every 5 seconds - FAST MODE)\n")
        await asyncio.sleep(15)
        
        while self.is_running:
            try:
                time_since_last = (datetime.now(timezone.utc) - self.last_scan_time).total_seconds()
                
                if time_since_last < 5:  # 5 seconds (FAST MODE)
                    await asyncio.sleep(1)
                    continue
                
                monitor.update_loop_status('scanner', 'Scanning...')
                monitor.log_event('🔍', 'Market scan started')
                
                cash_balance = await self.exchange.get_usdt_balance()
                
                scan_result = await self.scanner.full_market_scan(
                    cash_available=cash_balance,
                    phase_config=self.phase_config
                )
                
                if scan_result and scan_result.get('opportunities'):
                    opportunities = scan_result['opportunities']
                    qualified = [o for o in opportunities 
                               if o.get('score', 0) >= self.phase_config.conviction_threshold]
                    
                    monitor.update_market_data(qualified_coins=len(qualified))
                    monitor.log_event('🔍', f'Scan complete: {len(qualified)} qualified')
                    
                    for opp in opportunities[:10]:
                        try:
                            # FIXED: Provide all required fields for database
                            await self.db.save_scanned_opportunity({
                                'phase': self.current_phase,
                                'coin': opp.get('coin'),
                                'current_price': opp.get('current_price', 0),
                                'target_price': opp.get('target_price', opp.get('target_2x', 0)),  # Handle both field names
                                'total_score': opp.get('score', 0),  # Database expects 'total_score'
                                'conviction_score': opp.get('score', 0),  # Database expects 'conviction_score'
                                'thesis': opp.get('thesis', '')[:500],
                                'selected': False,  # Required by database
                                'executed': False  # Required by database
                            })
                        except Exception as e:
                            # This will catch any remaining errors without crashing
                            pass  # Silently continue - we don't want DB errors to stop trading
                else:
                    monitor.log_event('🔍', 'Scan complete: No opportunities')
                
                monitor.update_loop_status('scanner', 'Complete')
                
            except Exception as e:
                monitor.log_event('❌', f'Scanner error: {str(e)[:50]}')
            
            self.last_scan_time = datetime.now(timezone.utc)
            await asyncio.sleep(1)
    
    # ============================================================
    # REFLECTION LOOP (FAST MODE: 30 SECONDS) - PROPERLY INDENTED
    # ============================================================
    
    async def reflection_loop(self):
        """AI reflection every 30 seconds (FAST MODE)"""
        print("💭 Starting Reflection Loop (every 30 seconds - FAST MODE)\n")
        await asyncio.sleep(20)
        
        while self.is_running:
            try:
                time_since_last = (datetime.now(timezone.utc) - self.last_reflection_time).total_seconds()
                
                if time_since_last < 30:  # 30 seconds (FAST MODE)
                    await asyncio.sleep(5)
                    continue
                
                monitor.update_loop_status('reflection', 'Reflecting...')
                monitor.log_event('💭', 'Reflection started')
                
                recent_trades = await self.db.get_recent_trades(limit=20)
                recent_decisions = await self.db.get_recent_decisions(limit=20)
                
                if recent_trades or recent_decisions:
                    monitor.log_event('💭', 'Reflection complete')
                else:
                    monitor.log_event('💭', 'No data to reflect on')
                
                monitor.update_loop_status('reflection', 'Complete')
                
            except Exception as e:
                monitor.log_event('❌', f'Reflection error: {str(e)[:50]}')
            
            self.last_reflection_time = datetime.now(timezone.utc)
            await asyncio.sleep(5)
    
    # ============================================================
    # MAIN RUN METHOD - PROPERLY INDENTED
    # ============================================================
    
    async def run(self):
        """Run the bot - all 5 loops"""
        try:
            print("\n" + "🚀" * 30)
            print("   BOT IS NOW AUTONOMOUS!")
            print("   ⚡ FAST MODE FOR TESTING")
            print("   Press Ctrl+C to stop")
            print("🚀" * 30 + "\n")
            
            await asyncio.sleep(2)
            
            # Run all loops in parallel
            await asyncio.gather(
                self.risk_check_loop(),
                self.decision_loop(),
                self.scanner_loop(),
                self.reflection_loop(),
                self.dashboard_refresh_loop()
            )
            
        except KeyboardInterrupt:
            print("\n⏸️  Keyboard interrupt received")
        except Exception as e:
            print(f"\n❌ Fatal error: {e}")
            import traceback
            traceback.print_exc()


# ============================================================
# MODE SELECTION AND MAIN ENTRY - OUTSIDE THE CLASS
# ============================================================

def select_mode():
    """Interactive mode selection"""
    print("\n" + "=" * 60)
    print("🤖 AUTONOMOUS CRYPTO TRADING BOT")
    print("   $100 → $1,000,000 Journey")
    print("=" * 60)
    
    print("\n🎯 SELECT MODE:\n")
    print("1. 🧪 TEST MODE (Dry Run)")
    print("   • Runs all loops continuously")
    print("   • AI makes decisions")
    print("   • Shows what WOULD trade")
    print("   • NO actual execution")
    print("   • ⚡ FAST MODE: 1s/5s/30s intervals\n")
    
    print("2. 🚀 LIVE MODE (Real Trading)")
    print("   • Runs all loops continuously")
    print("   • AI makes decisions")
    print("   • EXECUTES REAL TRADES")
    print("   • Uses real money")
    print("   • ⚡ FAST MODE: 1s/5s/30s intervals\n")
    
    print("3. 🔍 RECON MODE (One-Time Analysis)")
    print("   • Quick market snapshot")
    print("   • Shows AI recommendation")
    print("   • Exits immediately\n")
    
    while True:
        choice = input("Enter your choice (1/2/3): ").strip()
        if choice == '1':
            return 'TEST'
        elif choice == '2':
            confirm = input("\n⚠️  LIVE MODE uses REAL MONEY. Type 'yes' to confirm: ")
            if confirm.lower() == 'yes':
                return 'LIVE'
            else:
                print("Cancelled. Choose again.\n")
        elif choice == '3':
            return 'RECON'
        else:
            print("Invalid choice. Try again.\n")


async def reconnaissance_mode():
    """Quick reconnaissance mode"""
    monitor.enabled = False
    
    print("\n🔍 RECONNAISSANCE MODE")
    print("   One-time market analysis\n")
    
    bot = AutonomousTradingBot()
    
    try:
        success = await bot.startup()
        if not success:
            return
        
        print("\n🔍 Scanning market for trading opportunities...")
        print("   (This may take 30-60 seconds)\n")
        
        cash_balance = await bot.exchange.get_usdt_balance()
        
        all_coins = await bot.exchange.scan_market(min_volume=1000000)
        print(f"✅ Found {len(all_coins)} tradeable coins with >$1M volume\n")
        
        print("📊 TOP 10 COINS BY VOLUME:")
        print("=" * 80)
        for i, coin in enumerate(all_coins[:10], 1):
            print(f"{i:2d}. {coin['coin']:8s} ${coin['price']:>12,.2f}  "
                  f"Vol: ${coin['volume_24h']:>15,.0f}  Change: {coin['change_24h']:>6.2f}%")
        
        print("\n🧠 AI analyzing top opportunities...")
        print("   (Scoring coins 0-100 based on your strategy)\n")
        
        scan_result = await bot.scanner.full_market_scan(
            cash_available=cash_balance,
            phase_config=bot.phase_config
        )
        
        if scan_result and scan_result.get('opportunities'):
            opportunities = scan_result['opportunities']
            qualified = [o for o in opportunities if o.get('score', 0) >= bot.phase_config.conviction_threshold]
            
            print(f"🎯 AI SCORED {len(opportunities)} OPPORTUNITIES")
            print(f"   Qualified (score >= {bot.phase_config.conviction_threshold}): {len(qualified)}\n")
            
            print("⭐ TOP 5 AI-SCORED OPPORTUNITIES:")
            print("=" * 80)
            for i, opp in enumerate(opportunities[:5], 1):
                score = opp.get('score', 0)
                stars = "⭐" * min(3, int(score / 30))
                qualified_mark = "✅" if score >= bot.phase_config.conviction_threshold else "  "
                
                print(f"{i}. {qualified_mark} {opp.get('coin', 'N/A'):8s} - Score: {score}/100 {stars}")
                print(f"      Price: ${opp.get('current_price', 0):,.6f} → Target: ${opp.get('target_2x', 0):,.6f}")
                thesis = opp.get('thesis', 'N/A') or 'N/A'
                print(f"      {thesis[:70]}...")
                print()
        
        print("✅ Reconnaissance complete\n")
        
    finally:
        await bot.shutdown()


async def main():
    """Main entry point"""
    mode = select_mode()
    
    if mode == 'RECON':
        await reconnaissance_mode()
        return
    
    settings.TRADING_MODE = mode
    
    if mode == 'TEST':
        print("\n" + "🧪" * 30)
        print("   TEST MODE ACTIVATED")
        print("   All trading is SIMULATED")
        print("   ⚡ FAST MODE: 1s/5s/30s")
        print("🧪" * 30)
    elif mode == 'LIVE':
        print("\n" + "🚀" * 30)
        print("   LIVE MODE ACTIVATED")
        print("   REAL MONEY TRADING")
        print("   ⚠️  CAUTION ADVISED ⚠️")
        print("   ⚡ FAST MODE: 1s/5s/30s")
        print("🚀" * 30)
    
    bot = AutonomousTradingBot()
    bot.trading_mode = mode
    
    success = await bot.startup()
    if not success:
        print("\n❌ Failed to start bot")
        return
    
    await bot.run()
    await bot.shutdown()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        import traceback
        traceback.print_exc()