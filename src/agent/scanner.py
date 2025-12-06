"""
Opportunity Scanner - Finds and scores trading opportunities

INSTALLATION INSTRUCTIONS:
Save this as: src/agent/scanner.py

This scans the market for opportunities and scores them using AI
"""
from typing import Dict, List, Optional
from src.exchange.market_data import MarketData
from src.agent.decision_engine import DecisionEngine


class OpportunityScanner:
    """Scans market and scores opportunities"""
    
    def __init__(self, market_data: MarketData, decision_engine: DecisionEngine):
        self.market_data = market_data
        self.decision_engine = decision_engine
    
    async def full_market_scan(self, cash_available: float, phase_config) -> Dict:
        """
        Full market scan - finds and scores all opportunities
        
        Args:
            cash_available: How much cash to trade with
            phase_config: Current phase configuration
            
        Returns:
            Dict with opportunities list and metadata
        """
        print("\n" + "=" * 50)
        print("🔍 STARTING MARKET SCAN")
        print("=" * 50)
        
        try:
            # 1. Get market overview
            print("📊 Getting market overview...")
            market_overview = await self.market_data.get_market_overview()
            
            if market_overview:
                btc_price = market_overview.get('btc_price', 0)
                btc_change = market_overview.get('btc_24h_change', 0)
                sentiment = market_overview.get('market_sentiment', 'N/A')
                trend = market_overview.get('btc_trend', 'N/A')
                print(f"   BTC: ${btc_price:,.2f} ({btc_change:+.2f}%)")
                print(f"   Sentiment: {sentiment}")
                print(f"   Trend: {trend}")
            else:
                print("   ⚠️  Could not get market overview")
            
            # 2. Get high volume coins
            print("\n📈 Scanning high volume coins...")
            high_volume = await self.market_data.get_high_volume_coins(limit=50)
            
            if not high_volume:
                print("   ❌ No coins found")
                return {
                    'opportunities': [],
                    'market_overview': market_overview,
                    'total_scanned': 0
                }
            
            print(f"   ✅ Found {len(high_volume)} coins")
            
            # 3. Score each opportunity
            print("\n🧠 Scoring opportunities with AI...")
            opportunities = []
            
            for i, coin_data in enumerate(high_volume[:20], 1):  # Top 20 only
                coin = coin_data.get('coin')
                
                # Simple scoring based on momentum and volume
                score = self._calculate_score(coin_data, market_overview, phase_config)
                
                # Get AI thesis if score is decent
                thesis = ""
                if score >= 60:
                    thesis = self._generate_thesis(coin_data, market_overview)
                
                opportunity = {
                    'coin': coin,
                    'score': score,
                    'current_price': coin_data.get('price', 0),
                    'change_24h': coin_data.get('change_24h', 0),
                    'volume_24h': coin_data.get('volume_24h', 0),
                    'target_2x': coin_data.get('price', 0) * 2,
                    'target_price': coin_data.get('price', 0) * 2,  # FIXED: Added target_price
                    'thesis': thesis,
                    'qualified': score >= phase_config.conviction_threshold
                }
                
                opportunities.append(opportunity)
                
                # Progress indicator
                if i % 5 == 0:
                    print(f"   Analyzed {i}/20 coins...")
            
            # Sort by score
            opportunities.sort(key=lambda x: x['score'], reverse=True)

            # ADD THIS to see top coins
            print("\n📊 TOP SCORING COINS:")
            for i, opp in enumerate(opportunities[:5], 1):
                if opp['qualified']:
                    print(f"   ✅ {i}. {opp['coin']:6s} - Score: {opp['score']}/100 - ${opp['current_price']:.4f}")
                    print(f"      24h: {opp['change_24h']:+.1f}% | Volume: ${opp['volume_24h']/1_000_000:.1f}M")
                else:
                    print(f"   ❌ {i}. {opp['coin']:6s} - Score: {opp['score']}/100 (below threshold)")
            
            qualified = [o for o in opportunities if o['qualified']]
            print(f"\n✅ Scan complete: {len(qualified)} qualified opportunities")
            
            return {
                'opportunities': opportunities,
                'market_overview': market_overview,
                'total_scanned': len(high_volume),
                'qualified_count': len(qualified)
            }
            
        except Exception as e:
            print(f"❌ Market scan error: {e}")
            import traceback
            traceback.print_exc()
            return {
                'opportunities': [],
                'market_overview': {},
                'total_scanned': 0
            }
    
    def _calculate_score(self, coin_data: Dict, market_overview: Dict, phase_config) -> int:
        """
        Calculate opportunity score (0-100)
        
        Factors:
        - Price momentum (24h change)
        - Volume strength
        - Market alignment
        - Risk factors
        """
        # MORE AGGRESSIVE BASE SCORE FOR PHASE 1
        score = 60 if hasattr(phase_config, 'phase_number') and phase_config.phase_number == 1 else 50
        
        change_24h = coin_data.get('change_24h', 0)
        volume_24h = coin_data.get('volume_24h', 0)
        
        # Momentum scoring (+/- 20 points)
        if change_24h > 10:
            score += 20
        elif change_24h > 5:
            score += 15
        elif change_24h > 2:
            score += 10
        elif change_24h > 0:
            score += 5
        elif change_24h > -2:
            score -= 5
        elif change_24h > -5:
            score -= 10
        else:
            score -= 20
        
        # Volume scoring (+/- 15 points)
        if volume_24h > 100_000_000:
            score += 15
        elif volume_24h > 50_000_000:
            score += 10
        elif volume_24h > 10_000_000:
            score += 5
        elif volume_24h < 1_000_000:
            score -= 10
        
        # Market alignment (+/- 10 points)
        if market_overview:
            btc_change = market_overview.get('btc_24h_change', 0)
            sentiment = market_overview.get('market_sentiment', 'NEUTRAL')
            
            # Reward coins moving with BTC in uptrend
            if btc_change > 0 and change_24h > 0:
                score += 10
            elif btc_change < 0 and change_24h > 0:
                # Counter-trend = risky but interesting
                score += 5
            
            # Sentiment bonus
            if sentiment in ['GREED', 'EXTREME_GREED'] and change_24h > 0:
                score += 5
        
        # Volatility check (-10 points if too volatile)
        if abs(change_24h) > 20:
            score -= 10
        
        # Keep in 0-100 range
        score = max(0, min(100, score))
        
        return score
    
    def _generate_thesis(self, coin_data: Dict, market_overview: Dict) -> str:
        """
        Generate investment thesis for a coin
        
        Simple rule-based thesis generation
        """
        coin = coin_data.get('coin')
        change = coin_data.get('change_24h', 0)
        volume = coin_data.get('volume_24h', 0)
        
        thesis_parts = []
        
        # Momentum
        if change > 10:
            thesis_parts.append(f"Strong momentum: +{change:.1f}% in 24h")
        elif change > 5:
            thesis_parts.append(f"Good momentum: +{change:.1f}% in 24h")
        elif change > 0:
            thesis_parts.append(f"Positive trend: +{change:.1f}% in 24h")
        
        # Volume
        if volume > 100_000_000:
            thesis_parts.append("Very high volume indicates strong interest")
        elif volume > 50_000_000:
            thesis_parts.append("High volume shows institutional activity")
        
        # Market context
        if market_overview:
            sentiment = market_overview.get('market_sentiment', 'NEUTRAL')
            if sentiment in ['GREED', 'EXTREME_GREED']:
                thesis_parts.append("Favorable market sentiment")
        
        # Target
        price = coin_data.get('price', 0)
        if price > 0:
            target = price * 2
            thesis_parts.append(f"2x target: ${target:,.6f}")
        
        # Combine
        if thesis_parts:
            return ". ".join(thesis_parts)
        else:
            return f"{coin} showing potential based on metrics"
    
    async def scan_for_entry(self, existing_positions: List, phase_config) -> Optional[Dict]:
        """
        Scan for new entry opportunity
        
        Used by decision loop to find potential buys
        """
        try:
            # Get breakout candidates
            candidates = await self.market_data.get_breakout_candidates(limit=10)
            
            if not candidates:
                return None
            
            # Filter out coins we already hold
            held_coins = [p.get('coin') for p in existing_positions]
            candidates = [c for c in candidates if c.get('coin') not in held_coins]
            
            if not candidates:
                return None
            
            # Score and return best
            market_overview = await self.market_data.get_market_overview()
            
            best_score = 0
            best_opportunity = None
            
            for coin_data in candidates:
                score = self._calculate_score(coin_data, market_overview, phase_config)
                
                if score > best_score and score >= phase_config.conviction_threshold:
                    best_score = score
                    best_opportunity = {
                        'coin': coin_data.get('coin'),
                        'score': score,
                        'current_price': coin_data.get('price', 0),
                        'target_price': coin_data.get('price', 0) * 2,  # FIXED: Added target_price
                        'thesis': self._generate_thesis(coin_data, market_overview)
                    }
            
            return best_opportunity
            
        except Exception as e:
            print(f"Error scanning for entry: {e}")
            return None