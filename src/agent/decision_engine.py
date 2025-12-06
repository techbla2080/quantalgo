"""
Decision Engine - AI-Controlled Dynamic Trading Parameters
Updated for full AI control over risk/reward ratios
"""
import json
import re
from typing import Dict, Optional
from datetime import datetime, timezone

class DecisionEngine:
    def __init__(self):
        from src.agent.llm_client import LLMClient
        self.llm = LLMClient()
    
    async def make_decision(self, 
                           portfolio_value: float,
                           cash_balance: float,
                           open_positions: list,
                           recent_trades: list,
                           market_overview: Dict,
                           current_drawdown: float = 0) -> Dict:
        """
        Let AI make fully autonomous decisions with dynamic parameters
        """
        
        # Build complete context
        context = {
            'portfolio_value': portfolio_value,
            'cash_balance': cash_balance,
            'open_positions': open_positions,
            'recent_trades': recent_trades[-10:] if recent_trades else [],
            'market_overview': market_overview,
            'current_drawdown': current_drawdown,
            'timestamp': datetime.now(timezone.utc).isoformat()
        }
        
        # Generate AI prompt with full control
        prompt = self._generate_full_control_prompt(context)
        
        # Get AI decision
        response = await self.llm.get_completion(prompt, temperature=0.7)
        
        try:
            # Parse AI response
            decision = self._parse_ai_decision(response)
            
            # Validate decision
            if self._validate_decision(decision, context):
                return decision
            else:
                return {'action': 'WAIT', 'reasoning': 'Invalid parameters from AI'}
                
        except Exception as e:
            print(f"Error parsing AI decision: {e}")
            return {'action': 'WAIT', 'reasoning': 'Error in decision parsing'}
    
    def _generate_full_control_prompt(self, context: Dict) -> str:
        """
        Give AI full control over trading decisions
        """
        # Calculate key metrics
        start_capital = 100
        current = context['portfolio_value']
        progress = ((current - start_capital) / start_capital) * 100
        
        # Format recent trades
        trades_summary = self._format_trades_summary(context['recent_trades'])
        win_rate = self._calculate_win_rate(context['recent_trades'])
        
        # Get best opportunity
        best_opp = context['market_overview'].get('best_opportunity', {})
        
        prompt = f"""You are an elite crypto trading AI with COMPLETE AUTONOMY over trading decisions.

## YOUR MISSION
Grow ${current:.2f} to $200 (currently {progress:+.1f}% progress)
You need {200 - current:.2f} more to complete Phase 1.

## CURRENT SITUATION
- Portfolio Value: ${current:.2f}
- Cash Available: ${context['cash_balance']:.2f}
- Open Positions: {len(context['open_positions'])}
- Current Drawdown: {context['current_drawdown']:.1f}%

## RECENT PERFORMANCE
{trades_summary}
Win Rate: {win_rate:.1f}%

## MARKET CONDITIONS
- BTC: ${context['market_overview'].get('btc_price', 0):,.2f} ({context['market_overview'].get('btc_24h_change', 0):+.1f}%)
- Market Sentiment: {context['market_overview'].get('market_sentiment', 'UNKNOWN')}
- Qualified Opportunities: {context['market_overview'].get('qualified_count', 0)}

## BEST OPPORTUNITY AVAILABLE
- Coin: {best_opp.get('coin', 'None')}
- Score: {best_opp.get('score', 0)}/100
- Price: ${best_opp.get('price', 0):.8f}
- 24h Change: {best_opp.get('change_24h', 0):+.1f}%
- Volume: ${best_opp.get('volume_24h', 0)/1_000_000:.1f}M
- Thesis: {best_opp.get('thesis', 'No thesis')}

## YOUR FULL CONTROL PARAMETERS

You must analyze this EXACT situation and decide:

1. **ACTION**: Should we BUY this opportunity, SELL a position, or WAIT?

2. **IF BUYING, YOU DECIDE**:
   - Target Profit %: Choose between 15-50% based on setup strength
   - Stop Loss %: Choose between 8-25% based on risk tolerance  
   - Position Size %: Choose between 20-50% of available cash based on conviction

3. **CONTEXT-AWARE DECISIONS**:
   - If behind target: Consider being more aggressive
   - If ahead: Can be more patient for quality
   - After losses: Maybe tighten risk
   - Strong momentum: Maybe larger targets
   - Market fear: Maybe smaller positions

4. **NEVER**:
   - Buy stablecoins (USDC, USDT, FDUSD, etc.)
   - Risk more than 50% on one trade
   - Ignore stop losses

## RESPONSE FORMAT (STRICT JSON)
{{
    "action": "BUY" or "WAIT" or "SELL",
    "confidence": 60-100,
    "reasoning": "Clear explanation of why these specific parameters now",
    "details": {{
        "coin": "symbol",
        "target_profit_percent": 15-50,
        "stop_loss_percent": 8-25,
        "position_size_percent": 20-50,
        "expected_win_probability": 30-80,
        "risk_reward_ratio": "1:X"
    }}
}}

Analyze deeply. Consider everything. Make the optimal decision for THIS moment."""

        return prompt
    
    def _format_trades_summary(self, recent_trades: list) -> str:
        """Format recent trades for AI context"""
        if not recent_trades:
            return "No recent trades"
        
        summary = "Last 5 trades:\n"
        for trade in recent_trades[-5:]:
            coin = trade.get('coin', 'UNKNOWN')
            pnl = trade.get('pnl_percent', 0)
            result = "WIN" if pnl > 0 else "LOSS"
            summary += f"  - {coin}: {pnl:+.1f}% ({result})\n"
        
        return summary
    
    def _calculate_win_rate(self, recent_trades: list) -> float:
        """Calculate win rate from recent trades"""
        if not recent_trades:
            return 0
        
        wins = sum(1 for t in recent_trades if t.get('pnl_percent', 0) > 0)
        return (wins / len(recent_trades)) * 100
    
    def _parse_ai_decision(self, response: str) -> Dict:
        """Parse AI response into decision dict"""
        try:
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                decision = json.loads(json_match.group())
                return decision
            else:
                print(f"No JSON found in response: {response}")
                return {'action': 'WAIT'}
        except json.JSONDecodeError as e:
            print(f"JSON parse error: {e}")
            return {'action': 'WAIT'}
    
    def _validate_decision(self, decision: Dict, context: Dict) -> bool:
        """Validate AI decision parameters"""
        if decision.get('action') == 'BUY':
            details = decision.get('details', {})
            
            # Check required fields
            required = ['target_profit_percent', 'stop_loss_percent', 'position_size_percent', 'coin']
            if not all(field in details for field in required):
                print(f"Missing required fields in decision")
                return False
            
            # Validate ranges
            if not (15 <= details['target_profit_percent'] <= 50):
                return False
            if not (8 <= details['stop_loss_percent'] <= 25):
                return False
            if not (20 <= details['position_size_percent'] <= 50):
                return False
            
            # Don't buy stablecoins
            coin = details.get('coin', '')
            if coin in ['USDC', 'USDT', 'FDUSD', 'BUSD', 'TUSD', 'DAI']:
                return False
        
        return True