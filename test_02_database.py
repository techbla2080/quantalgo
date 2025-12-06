"""
TEST 2: Database System
Tests if your database creates tables and can store/retrieve data

SAVE THIS AS: test_02_database.py
RUN: python test_02_database.py
"""
import asyncio
from src.database.db_manager import Database
from src.database.portfolio_tracker import PortfolioTracker
from datetime import datetime

async def test_database():
    print("=" * 60)
    print("TEST 2: DATABASE SYSTEM")
    print("=" * 60)
    
    # Test 1: Connect to database
    print("\n✅ Test 1: Database Connection")
    db = Database()
    await db.connect()
    print("   Database connected successfully!")
    
    # Test 2: Save a trade
    print("\n✅ Test 2: Save Trade")
    trade_data = {
        'phase': 1,
        'action': 'BUY',
        'coin': 'BTC',
        'entry_price': 50000,
        'quantity': 0.002,
        'position_size_usd': 100,
        'stop_loss': 47500,
        'take_profit': 100000,
        'conviction_score': 85,
        'reasoning': 'Test trade for validation',
        'status': 'open'
    }
    trade_id = await db.save_trade(trade_data)
    print(f"   Trade saved with ID: {trade_id}")
    
    # Test 3: Retrieve trades
    print("\n✅ Test 3: Retrieve Trades")
    trades = await db.get_recent_trades(5)
    print(f"   Found {len(trades)} trades in database")
    if trades:
        latest = trades[0]
        print(f"   Latest: {latest['action']} {latest['coin']} @ ${latest.get('entry_price', 0):,.2f}")
    
    # Test 4: Save a decision
    print("\n✅ Test 4: Save Decision")
    decision_data = {
        'phase': 1,
        'portfolio_value': 100,
        'decision_type': 'new_opportunity',
        'coin': 'ETH',
        'action': 'BUY',
        'reasoning': 'Test decision',
        'conviction_score': 80,
        'market_sentiment': 'NEUTRAL',
        'executed': False
    }
    decision_id = await db.save_decision(decision_data)
    print(f"   Decision saved with ID: {decision_id}")
    
    # Test 5: Save portfolio snapshot
    print("\n✅ Test 5: Save Portfolio Snapshot")
    snapshot_data = {
        'phase': 1,
        'total_value': 102,
        'cash_balance': 50,
        'positions_value': 52,
        'num_positions': 1,
        'phase_start_value': 100,
        'peak_value': 102,
        'drawdown_percentage': 0
    }
    snapshot_id = await db.save_portfolio_snapshot(snapshot_data)
    print(f"   Snapshot saved with ID: {snapshot_id}")
    
    # Test 6: Get system state
    print("\n✅ Test 6: System State")
    state = await db.get_system_state()
    print(f"   Current Phase: {state.get('current_phase', 'N/A')}")
    print(f"   Phase Start Value: ${state.get('phase_start_value', 0):.2f}")
    print(f"   Trading Active: {state.get('is_trading_active', False)}")
    print(f"   Emergency Stop: {state.get('emergency_stop_active', False)}")
    
    # Test 7: Trade statistics
    print("\n✅ Test 7: Trade Statistics")
    stats = await db.get_trades_stats()
    print(f"   Total Trades: {stats['total_trades']}")
    print(f"   Win Rate: {stats['win_rate'] * 100:.1f}%")
    print(f"   Total P&L: ${stats['total_pnl']:.2f}")
    
    await db.close()
    print("\n   Database closed successfully!")
    
    print("\n" + "=" * 60)
    print("DATABASE TEST COMPLETE")
    print("=" * 60)

# Test Portfolio Tracker
async def test_portfolio_tracker():
    print("\n" + "=" * 60)
    print("TEST 2B: PORTFOLIO TRACKER")
    print("=" * 60)
    
    tracker = PortfolioTracker()
    
    # Test 1: Update cash
    print("\n✅ Test 1: Cash Balance")
    tracker.update_cash(100)
    print(f"   Cash: ${tracker.cash_balance:.2f}")
    
    # Test 2: Add position
    print("\n✅ Test 2: Add Position")
    tracker.update_position('BTC', {
        'entry_price': 50000,
        'quantity': 0.002,
        'current_value': 102
    })
    print(f"   Added BTC position")
    
    # Test 3: Calculate totals
    print("\n✅ Test 3: Portfolio Totals")
    total = tracker.get_total_value()
    positions_value = tracker.get_positions_value()
    print(f"   Total Value: ${total:.2f}")
    print(f"   Cash: ${tracker.cash_balance:.2f}")
    print(f"   Positions: ${positions_value:.2f}")
    print(f"   Position Count: {tracker.get_position_count()}")
    
    # Test 4: Calculate drawdown
    print("\n✅ Test 4: Drawdown Calculation")
    drawdown = tracker.calculate_drawdown(100)
    print(f"   Peak: ${tracker.peak_value:.2f}")
    print(f"   Current: ${total:.2f}")
    print(f"   Drawdown: {drawdown * 100:.2f}%")
    
    # Test 5: Position P&L
    print("\n✅ Test 5: Position P&L")
    pnl = tracker.get_position_pnl('BTC', 51000)
    print(f"   Entry: ${50000:.2f}")
    print(f"   Current: ${51000:.2f}")
    print(f"   P&L: ${pnl['pnl_usd']:.2f} ({pnl['pnl_percentage']:.2f}%)")
    
    print("\n" + "=" * 60)
    print("PORTFOLIO TRACKER TEST COMPLETE")
    print("=" * 60)

async def main():
    await test_database()
    await test_portfolio_tracker()

if __name__ == "__main__":
    asyncio.run(main())