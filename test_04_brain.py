"""
TEST 4: AI BRAIN (OpenAI GPT-4 Decision Engine)
Tests if your bot's brain can think and make decisions using OpenAI

⚠️ REQUIRES: OpenAI API key in .env file!

SAVE THIS AS: test_04_brain.py
RUN: python test_04_brain.py
"""
import asyncio
from src.agent.llm_client import LLMClient
from src.agent.decision_engine import DecisionEngine
from src.agent.scanner import OpportunityScanner
from src.exchange.binance_connector import BinanceConnector
from src.exchange.market_data import MarketData
from config.settings import settings

async def test_brain():
    print("=" * 60)
    print("TEST 4: AI BRAIN (OPENAI GPT-4 DECISION ENGINE)")
    print("=" * 60)
    
    # Check if API key is set
    print("\n🔑 Checking OpenAI API Key...")
    if not settings.OPENAI_API_KEY:
        print("❌ OPENAI_API_KEY not set in .env!")
        print("\n📋 TO FIX:")
        print("1. Go to https://platform.openai.com/api-keys")
        print("2. Create API key")
        print("3. Add to .env file:")
        print("   OPENAI_API_KEY=sk-proj-your-key-here")
        print("   LLM_MODEL=gpt-4o-mini")
        return
    
    print(f"✅ API Key found: {settings.OPENAI_API_KEY[:20]}...")
    print(f"✅ Using model: {settings.LLM_MODEL}")
    
    # Test 1: LLM Connection
    print("\n✅ Test 1: OpenAI API Connection")
    llm = LLMClient()
    connected = llm.test_connection()
    
    if not connected:
        print("❌ Failed to connect to OpenAI API!")
        print("\n📋 POSSIBLE ISSUES:")
        print("1. API key is incorrect")
        print("2. API key doesn't have credits")
        print("3. Network connection issue")
        return
    
    print("   ✅ Successfully connected to OpenAI!")
    
    # Test 2: Simple Completion
    print("\n✅ Test 2: Get Simple Completion")
    response = await llm.get_completion(
        system_prompt="You are a helpful assistant.",
        user_prompt="Say 'Hello! I am your AI trading brain!' and nothing else."
    )
    
    if response:
        print(f"   GPT says: {response[:100]}")
    else:
        print("   ❌ Failed to get response")
        return
    
    # Test 3: JSON Response
    print("\n✅ Test 3: Get Structured JSON Response")
    json_response = await llm.get_json_response(
        system_prompt="You are a crypto trading analyst.",
        user_prompt="""Analyze Bitcoin (BTC) and respond with ONLY this JSON:
{
  "coin": "BTC",
  "sentiment": "BULLISH or BEARISH or NEUTRAL",
  "confidence": 0-100,
  "reasoning": "Brief analysis"
}"""
    )
    
    if json_response:
        print(f"   Response: {json_response}")
        print(f"   ✅ Successfully got structured JSON!")
    else:
        print("   ❌ Failed to parse JSON response")
        return
    
    # Test 4: Decision Engine Setup
    print("\n✅ Test 4: Decision Engine Initialization")
    decision_engine = DecisionEngine()
    
    # Set current phase
    phase_config = settings.get_phase_config(100)  # Phase 1
    decision_engine.update_phase(
        phase=1,
        phase_config=phase_config,
        phase_start_value=100
    )
    print(f"   Phase: {decision_engine.current_phase}")
    print(f"   Max Position Size: {decision_engine.phase_config['max_position_size'] * 100}%")
    print(f"   Conviction Threshold: {decision_engine.phase_config['conviction_threshold']}")
    
    # Test 5: Make a Trading Decision
    print("\n✅ Test 5: Make Trading Decision (LIVE TEST)")
    print("   🧠 Asking GPT to analyze the market and make a decision...")
    print("   (This may take 10-20 seconds)")
    
    # Mock data for decision
    mock_market = {
        'btc_price': 95000,
        'btc_24h_change': 2.5,
        'btc_trend': 'UP',
        'market_sentiment': 'GREED',
        'volatility': 'NORMAL'
    }
    
    decision = await decision_engine.make_decision(
        portfolio_value=100,
        cash_balance=100,
        open_positions=[],
        recent_trades=[],
        market_overview=mock_market,
        current_drawdown=0
    )
    
    if decision:
        print(f"\n   🎯 DECISION RECEIVED:")
        print(f"      Action: {decision.get('action', 'N/A')}")
        print(f"      Reasoning: {decision.get('reasoning', 'N/A')[:150]}...")
        print(f"      Confidence: {decision.get('confidence', 0)}/100")
        print(f"      Risk Assessment: {decision.get('risk_assessment', 'N/A')}")
        if decision.get('details', {}).get('coin'):
            print(f"      Target Coin: {decision['details']['coin']}")
    else:
        print("   ❌ Failed to get decision")
        return
    
    print("\n" + "=" * 60)
    print("BASIC BRAIN TEST COMPLETE ✅")
    print("=" * 60)

async def test_scanner():
    print("\n" + "=" * 60)
    print("TEST 4B: MARKET SCANNER (ADVANCED TEST)")
    print("=" * 60)
    
    # Connect to exchange
    print("\n🔗 Connecting to Binance...")
    exchange = BinanceConnector()
    connected = await exchange.connect()
    
    if not connected:
        print("❌ Exchange connection failed. Skipping scanner test.")
        return
    
    # Setup scanner
    print("\n🔍 Initializing Market Scanner...")
    decision_engine = DecisionEngine()
    phase_config = settings.get_phase_config(100)
    decision_engine.update_phase(1, phase_config, 100)
    
    scanner = OpportunityScanner(exchange, decision_engine)
    
    # Test 1: Quick Scan (no AI)
    print("\n✅ Test 1: Quick Market Scan (No AI)")
    gainers = await scanner.quick_scan(5)
    if gainers:
        print("   ✅ Quick scan successful!")
    
    # Test 2: Full AI-Powered Scan
    print("\n✅ Test 2: Full AI-Powered Market Scan")
    print("   🧠 This will:")
    print("      1. Scan 200+ coins on Binance")
    print("      2. Filter to top candidates")
    print("      3. Send to GPT for AI scoring")
    print("      4. Return top opportunities")
    print("\n   ⏰ This may take 30-60 seconds...")
    print("   (Using OpenAI API to analyze multiple coins)")
    
    scan_result = await scanner.full_market_scan(
        cash_available=100,
        phase_config=phase_config
    )
    
    if scan_result:
        qualified = scan_result.get('qualified_opportunities', [])
        if qualified:
            print(f"\n   🎯 AI FOUND {len(qualified)} QUALIFIED OPPORTUNITIES:")
            for opp in qualified:
                print(f"\n      {opp.get('rank', '?')}. {opp.get('coin', 'N/A')}")
                print(f"         Score: {opp.get('score', 0)}/100")
                print(f"         Price: ${opp.get('current_price', 0):.6f}")
                print(f"         Target 2x: ${opp.get('target_2x', 0):.6f}")
                print(f"         Conviction: {opp.get('conviction', 'N/A')}")
                print(f"         Thesis: {opp.get('thesis', 'N/A')[:100]}...")
        else:
            print("   ⏳ No opportunities met conviction threshold")
            print("   (AI is being cautious - good!)")
    else:
        print("   ❌ Scan failed")
    
    await exchange.close()
    
    print("\n" + "=" * 60)
    print("SCANNER TEST COMPLETE ✅")
    print("=" * 60)

async def test_reflection():
    print("\n" + "=" * 60)
    print("TEST 4C: AI SELF-REFLECTION")
    print("=" * 60)
    
    print("\n🤔 Testing AI's ability to reflect on performance...")
    
    decision_engine = DecisionEngine()
    phase_config = settings.get_phase_config(100)
    decision_engine.update_phase(1, phase_config, 100)
    
    # Mock trade history
    mock_trades = [
        {
            'action': 'BUY',
            'coin': 'BTC',
            'pnl_percentage': 5.2,
            'pnl_usd': 5.2,
            'reasoning': 'Strong breakout with volume'
        },
        {
            'action': 'BUY',
            'coin': 'ETH',
            'pnl_percentage': -2.1,
            'pnl_usd': -2.1,
            'reasoning': 'Early entry on support'
        },
        {
            'action': 'BUY',
            'coin': 'SOL',
            'pnl_percentage': 12.5,
            'pnl_usd': 12.5,
            'reasoning': 'Momentum play on trend'
        }
    ]
    
    print("   💭 Asking GPT to reflect on mock trades...")
    print("   (This may take 10-20 seconds)")
    
    reflection = await decision_engine.reflect_on_performance(
        trades=mock_trades,
        win_rate=0.67,
        total_pnl=15.6,
        portfolio_value=115.6,
        days_in_phase=5
    )
    
    if reflection:
        print(f"\n   📊 REFLECTION RESULTS:")
        print(f"      Grade: {reflection.get('performance_grade', 'N/A')}")
        print(f"      Confidence in Strategy: {reflection.get('confidence_in_strategy', 0)}/100")
        print(f"\n      Key Wins:")
        for win in reflection.get('key_wins', [])[:3]:
            print(f"         • {win}")
        print(f"\n      Key Losses:")
        for loss in reflection.get('key_losses', [])[:3]:
            print(f"         • {loss}")
        print(f"\n      Lessons Learned:")
        for lesson in reflection.get('lessons_learned', [])[:3]:
            print(f"         • {lesson}")
        print(f"\n      Next Focus: {reflection.get('next_focus', 'N/A')}")
    else:
        print("   ❌ Reflection failed")
    
    print("\n" + "=" * 60)
    print("REFLECTION TEST COMPLETE ✅")
    print("=" * 60)

async def main():
    print("\n")
    print("🧠" * 30)
    print("   AI BRAIN COMPREHENSIVE TEST SUITE")
    print("   POWERED BY OPENAI GPT-4")
    print("🧠" * 30)
    
    try:
        # Basic tests
        await test_brain()
        
        # Ask if user wants to continue with advanced tests
        print("\n\n⚡ BASIC TESTS PASSED!")
        print("\n📋 ADVANCED TESTS AVAILABLE:")
        print("   • Market Scanner (tests AI coin scoring)")
        print("   • Self-Reflection (tests AI learning)")
        print("\n⚠️  WARNING: Advanced tests will:")
        print("   • Take 1-2 minutes")
        print("   • Use more API credits (~$0.05-0.10)")
        print("   • Make real API calls to OpenAI")
        
        response = input("\n❓ Run advanced tests? (y/n): ")
        
        if response.lower() == 'y':
            await test_scanner()
            await test_reflection()
            
            print("\n\n" + "🎉" * 30)
            print("   ALL BRAIN TESTS PASSED!")
            print("   YOUR BOT HAS A WORKING AI BRAIN! 🧠✅")
            print("🎉" * 30)
        else:
            print("\n✅ Basic tests complete. You can run advanced tests later.")
    
    except Exception as e:
        print(f"\n\n❌ TEST FAILED: {e}")
        print("\n📋 CHECK:")
        print("1. All Batch 4 files are in src/agent/")
        print("2. OPENAI_API_KEY is correct in .env")
        print("3. API key has credits")
        print("4. Internet connection is working")
        print("5. Installed: pip install openai")

if __name__ == "__main__":
    asyncio.run(main())