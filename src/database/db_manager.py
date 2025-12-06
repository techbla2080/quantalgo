"""
Database management for autonomous trading bot

INSTALLATION INSTRUCTIONS:
Save this as: src/database/db_manager.py

This manages all data storage:
- Trades (executed trades)
- Decisions (AI decision logs)
- Reflections (AI learning)
- Portfolio snapshots
- Phase completions
- System state
- Scanned opportunities
"""
import aiosqlite
import json
from datetime import datetime
from typing import List, Dict, Optional, Any
from config.settings import settings


class Database:
    """Async database manager for all bot data"""
    
    def __init__(self, db_path: str = settings.DATABASE_PATH):
        self.db_path = db_path
        self.conn: Optional[aiosqlite.Connection] = None
    
    async def connect(self):
        """Initialize database connection and create tables"""
        self.conn = await aiosqlite.connect(self.db_path)
        self.conn.row_factory = aiosqlite.Row
        await self._create_tables()
        await self.init_system_state()
        print(f"✅ Database connected: {self.db_path}")
    
    async def close(self):
        """Close database connection"""
        if self.conn:
            await self.conn.close()
    
    async def _create_tables(self):
        """Create all necessary database tables"""
        
        # Trades table
        await self.conn.execute("""
            CREATE TABLE IF NOT EXISTS trades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                phase INTEGER NOT NULL,
                action TEXT NOT NULL,
                coin TEXT NOT NULL,
                entry_price REAL,
                exit_price REAL,
                quantity REAL NOT NULL,
                position_size_usd REAL NOT NULL,
                stop_loss REAL,
                take_profit REAL,
                pnl_percentage REAL,
                pnl_usd REAL,
                duration_seconds INTEGER,
                reasoning TEXT,
                conviction_score INTEGER,
                status TEXT NOT NULL,
                portfolio_value_before REAL,
                portfolio_value_after REAL
            )
        """)
        
        # Decisions table
        await self.conn.execute("""
            CREATE TABLE IF NOT EXISTS decisions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                phase INTEGER NOT NULL,
                portfolio_value REAL NOT NULL,
                decision_type TEXT NOT NULL,
                coin TEXT,
                action TEXT NOT NULL,
                reasoning TEXT NOT NULL,
                conviction_score INTEGER,
                market_sentiment TEXT,
                executed BOOLEAN NOT NULL
            )
        """)
        
        # Reflections table
        await self.conn.execute("""
            CREATE TABLE IF NOT EXISTS reflections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                phase INTEGER NOT NULL,
                period TEXT NOT NULL,
                performance_assessment TEXT NOT NULL,
                winning_patterns TEXT,
                losing_patterns TEXT,
                parameter_updates TEXT,
                actionable_insights TEXT,
                self_assessment_score INTEGER,
                full_reflection TEXT NOT NULL
            )
        """)
        
        # Portfolio snapshots
        await self.conn.execute("""
            CREATE TABLE IF NOT EXISTS portfolio_snapshots (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                phase INTEGER NOT NULL,
                total_value REAL NOT NULL,
                cash_balance REAL NOT NULL,
                positions_value REAL NOT NULL,
                num_positions INTEGER NOT NULL,
                daily_pnl REAL,
                phase_start_value REAL NOT NULL,
                peak_value REAL NOT NULL,
                drawdown_percentage REAL NOT NULL
            )
        """)
        
        # Phase completions
        await self.conn.execute("""
            CREATE TABLE IF NOT EXISTS phase_completions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                phase_number INTEGER NOT NULL,
                start_value REAL NOT NULL,
                end_value REAL NOT NULL,
                gain_percentage REAL NOT NULL,
                gain_usd REAL NOT NULL,
                duration_days INTEGER NOT NULL,
                total_trades INTEGER NOT NULL,
                win_rate REAL NOT NULL,
                best_trade TEXT,
                completion_notes TEXT
            )
        """)
        
        # System state (singleton table)
        await self.conn.execute("""
            CREATE TABLE IF NOT EXISTS system_state (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                current_phase INTEGER NOT NULL,
                phase_start_value REAL NOT NULL,
                phase_start_date TEXT NOT NULL,
                phase_peak_value REAL NOT NULL,
                is_trading_active BOOLEAN NOT NULL,
                emergency_stop_active BOOLEAN NOT NULL,
                last_decision_time TEXT,
                last_scan_time TEXT,
                last_reflection_time TEXT
            )
        """)
        
        # Scanned opportunities
        await self.conn.execute("""
            CREATE TABLE IF NOT EXISTS scanned_opportunities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scan_timestamp TEXT NOT NULL,
                phase INTEGER NOT NULL,
                coin TEXT NOT NULL,
                current_price REAL NOT NULL,
                target_price REAL NOT NULL,
                total_score INTEGER NOT NULL,
                conviction_score INTEGER NOT NULL,
                thesis TEXT NOT NULL,
                selected BOOLEAN NOT NULL,
                executed BOOLEAN NOT NULL
            )
        """)
        
        await self.conn.commit()
    
    # ========== TRADE METHODS ==========
    
    async def save_trade(self, trade_data: Dict[str, Any]) -> int:
        """Save a trade"""
        cursor = await self.conn.execute("""
            INSERT INTO trades (
                timestamp, phase, action, coin, entry_price, exit_price,
                quantity, position_size_usd, stop_loss, take_profit,
                pnl_percentage, pnl_usd, duration_seconds, reasoning,
                conviction_score, status, portfolio_value_before, portfolio_value_after
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            trade_data.get('timestamp', datetime.utcnow().isoformat()),
            trade_data['phase'],
            trade_data['action'],
            trade_data['coin'],
            trade_data.get('entry_price'),
            trade_data.get('exit_price'),
            trade_data['quantity'],
            trade_data['position_size_usd'],
            trade_data.get('stop_loss'),
            trade_data.get('take_profit'),
            trade_data.get('pnl_percentage'),
            trade_data.get('pnl_usd'),
            trade_data.get('duration_seconds'),
            trade_data.get('reasoning'),
            trade_data.get('conviction_score'),
            trade_data['status'],
            trade_data.get('portfolio_value_before'),
            trade_data.get('portfolio_value_after')
        ))
        await self.conn.commit()
        return cursor.lastrowid
    
    async def get_recent_trades(self, limit: int = 20) -> List[Dict]:
        """Get recent trades"""
        cursor = await self.conn.execute("""
            SELECT * FROM trades 
            ORDER BY timestamp DESC 
            LIMIT ?
        """, (limit,))
        rows = await cursor.fetchall()
        return [dict(row) for row in rows]
    
    async def get_trades_stats(self, phase: Optional[int] = None) -> Dict:
        """Get trading statistics"""
        query = "SELECT * FROM trades WHERE status = 'closed'"
        params = []
        
        if phase:
            query += " AND phase = ?"
            params.append(phase)
        
        cursor = await self.conn.execute(query, params)
        trades = await cursor.fetchall()
        
        if not trades:
            return {
                'total_trades': 0,
                'winning_trades': 0,
                'losing_trades': 0,
                'win_rate': 0.0,
                'avg_win': 0.0,
                'avg_loss': 0.0,
                'total_pnl': 0.0,
                'profit_factor': 0.0
            }
        
        trades = [dict(t) for t in trades]
        wins = [t for t in trades if t.get('pnl_percentage', 0) > 0]
        losses = [t for t in trades if t.get('pnl_percentage', 0) < 0]
        
        total_win_pnl = sum(t.get('pnl_usd', 0) for t in wins)
        total_loss_pnl = abs(sum(t.get('pnl_usd', 0) for t in losses))
        
        return {
            'total_trades': len(trades),
            'winning_trades': len(wins),
            'losing_trades': len(losses),
            'win_rate': len(wins) / len(trades) if trades else 0.0,
            'avg_win': sum(t.get('pnl_percentage', 0) for t in wins) / len(wins) if wins else 0.0,
            'avg_loss': sum(t.get('pnl_percentage', 0) for t in losses) / len(losses) if losses else 0.0,
            'total_pnl': sum(t.get('pnl_usd', 0) for t in trades),
            'profit_factor': total_win_pnl / total_loss_pnl if total_loss_pnl > 0 else 0.0
        }
    
    # ========== DECISION METHODS ==========
    
    async def save_decision(self, decision_data: Dict[str, Any]) -> int:
        """Save AI decision"""
        cursor = await self.conn.execute("""
            INSERT INTO decisions (
                timestamp, phase, portfolio_value, decision_type, coin,
                action, reasoning, conviction_score, market_sentiment, executed
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            decision_data.get('timestamp', datetime.utcnow().isoformat()),
            decision_data['phase'],
            decision_data['portfolio_value'],
            decision_data['decision_type'],
            decision_data.get('coin'),
            decision_data['action'],
            decision_data['reasoning'],
            decision_data.get('conviction_score'),
            decision_data.get('market_sentiment'),
            decision_data.get('executed', False)
        ))
        await self.conn.commit()
        return cursor.lastrowid
    
    # ========== REFLECTION METHODS ==========
    
    async def save_reflection(self, reflection_data: Dict[str, Any]) -> int:
        """Save AI reflection"""
        cursor = await self.conn.execute("""
            INSERT INTO reflections (
                timestamp, phase, period, performance_assessment,
                winning_patterns, losing_patterns, parameter_updates,
                actionable_insights, self_assessment_score, full_reflection
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            reflection_data.get('timestamp', datetime.utcnow().isoformat()),
            reflection_data['phase'],
            reflection_data['period'],
            reflection_data['performance_assessment'],
            json.dumps(reflection_data.get('winning_patterns', [])),
            json.dumps(reflection_data.get('losing_patterns', [])),
            json.dumps(reflection_data.get('parameter_updates', {})),
            json.dumps(reflection_data.get('actionable_insights', [])),
            reflection_data.get('self_assessment_score'),
            json.dumps(reflection_data.get('full_reflection', {}))
        ))
        await self.conn.commit()
        return cursor.lastrowid
    
    # ========== PORTFOLIO METHODS ==========
    
    async def save_portfolio_snapshot(self, snapshot_data: Dict[str, Any]) -> int:
        """Save portfolio snapshot"""
        cursor = await self.conn.execute("""
            INSERT INTO portfolio_snapshots (
                timestamp, phase, total_value, cash_balance, positions_value,
                num_positions, daily_pnl, phase_start_value, peak_value, drawdown_percentage
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            snapshot_data.get('timestamp', datetime.utcnow().isoformat()),
            snapshot_data['phase'],
            snapshot_data['total_value'],
            snapshot_data['cash_balance'],
            snapshot_data['positions_value'],
            snapshot_data['num_positions'],
            snapshot_data.get('daily_pnl'),
            snapshot_data['phase_start_value'],
            snapshot_data['peak_value'],
            snapshot_data['drawdown_percentage']
        ))
        await self.conn.commit()
        return cursor.lastrowid
    
    async def get_latest_snapshot(self) -> Optional[Dict]:
        """Get latest portfolio snapshot"""
        cursor = await self.conn.execute("""
            SELECT * FROM portfolio_snapshots 
            ORDER BY timestamp DESC 
            LIMIT 1
        """)
        row = await cursor.fetchone()
        return dict(row) if row else None
    
    # ========== SYSTEM STATE METHODS ==========
    
    async def init_system_state(self):
        """Initialize system state if not exists"""
        cursor = await self.conn.execute("SELECT * FROM system_state WHERE id = 1")
        row = await cursor.fetchone()
        
        if not row:
            await self.conn.execute("""
                INSERT INTO system_state (
                    id, current_phase, phase_start_value, phase_start_date,
                    phase_peak_value, is_trading_active, emergency_stop_active
                ) VALUES (1, 1, ?, ?, ?, 1, 0)
            """, (
                settings.INITIAL_CAPITAL,
                datetime.utcnow().isoformat(),
                settings.INITIAL_CAPITAL
            ))
            await self.conn.commit()
            print(f"🎯 System state initialized - Phase 1 at ${settings.INITIAL_CAPITAL}")
    
    async def get_system_state(self) -> Dict:
        """Get current system state"""
        cursor = await self.conn.execute("SELECT * FROM system_state WHERE id = 1")
        row = await cursor.fetchone()
        return dict(row) if row else {}
    
    async def update_system_state(self, updates: Dict[str, Any]):
        """Update system state"""
        set_clause = ", ".join([f"{k} = ?" for k in updates.keys()])
        values = list(updates.values())
        
        await self.conn.execute(f"""
            UPDATE system_state 
            SET {set_clause}
            WHERE id = 1
        """, values)
        await self.conn.commit()
    
    # ========== PHASE COMPLETION METHODS ==========
    
    async def save_phase_completion(self, completion_data: Dict[str, Any]) -> int:
        """Save phase completion"""
        cursor = await self.conn.execute("""
            INSERT INTO phase_completions (
                timestamp, phase_number, start_value, end_value,
                gain_percentage, gain_usd, duration_days, total_trades,
                win_rate, best_trade, completion_notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            completion_data.get('timestamp', datetime.utcnow().isoformat()),
            completion_data['phase_number'],
            completion_data['start_value'],
            completion_data['end_value'],
            completion_data['gain_percentage'],
            completion_data['gain_usd'],
            completion_data['duration_days'],
            completion_data['total_trades'],
            completion_data['win_rate'],
            completion_data.get('best_trade'),
            completion_data.get('completion_notes')
        ))
        await self.conn.commit()
        return cursor.lastrowid
    
    # ========== SCANNER METHODS ==========
    
    async def save_scanned_opportunity(self, opportunity_data: Dict[str, Any]) -> int:
        """Save scanned opportunity"""
        cursor = await self.conn.execute("""
            INSERT INTO scanned_opportunities (
                scan_timestamp, phase, coin, current_price, target_price,
                total_score, conviction_score, thesis, selected, executed
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            opportunity_data.get('scan_timestamp', datetime.utcnow().isoformat()),
            opportunity_data['phase'],
            opportunity_data['coin'],
            opportunity_data['current_price'],
            opportunity_data['target_price'],
            opportunity_data['total_score'],
            opportunity_data['conviction_score'],
            opportunity_data['thesis'],
            opportunity_data.get('selected', False),
            opportunity_data.get('executed', False)
        ))
        await self.conn.commit()
        return cursor.lastrowid