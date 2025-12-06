"""
TEST 1: Configuration System
Tests if your settings and phase configs work

SAVE THIS AS: test_01_config.py
RUN: python test_01_config.py
"""
from config.settings import settings

print("=" * 60)
print("TEST 1: CONFIGURATION SYSTEM")
print("=" * 60)

# Test 1: Basic settings
print("\n✅ Test 1: Basic Settings")
print(f"   Initial Capital: ${settings.INITIAL_CAPITAL}")
print(f"   Base Currency: {settings.BASE_CURRENCY}")
print(f"   Max Drawdown: {settings.MAX_DRAWDOWN * 100}%")
print(f"   Total Phases: {settings.TOTAL_PHASES}")
print(f"   LLM Model: {settings.LLM_MODEL}")

# Test 2: Phase configurations
print("\n✅ Test 2: Phase Configurations")
test_values = [100, 500, 5000, 50000, 500000]
for value in test_values:
    phase = settings.get_phase_config(value)
    print(f"   ${value:,} → Phase {phase.phase_number}")
    print(f"      Max Position: {phase.max_position_size * 100}%")
    print(f"      Stop Loss: {phase.default_stop_loss * 100}%")
    print(f"      Conviction: {phase.conviction_threshold}/100")
    print(f"      Risk Level: {phase.risk_level}")

# Test 3: Check all 14 phases exist
print("\n✅ Test 3: All 14 Phases Defined")
for i in range(1, 15):
    if i in settings.PHASES:
        phase = settings.PHASES[i]
        print(f"   Phase {i}: ${phase.capital_range_min:,} - ${phase.capital_range_max:,}")
    else:
        print(f"   ❌ Phase {i}: MISSING!")

# Test 4: Environment variables
print("\n✅ Test 4: Environment Variables")
print(f"   Anthropic API Key: {'✅ SET' if settings.ANTHROPIC_API_KEY else '❌ NOT SET'}")
print(f"   Binance API Key: {'✅ SET' if settings.BINANCE_API_KEY else '❌ NOT SET'}")
print(f"   Binance Secret: {'✅ SET' if settings.BINANCE_API_SECRET else '❌ NOT SET'}")
print(f"   Use Testnet: {settings.USE_TESTNET}")

print("\n" + "=" * 60)
print("CONFIGURATION TEST COMPLETE")
print("=" * 60)