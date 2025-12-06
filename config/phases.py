"""
Phase Configuration - 14 Phases from $100 to $1M

Each phase represents a 2x multiplier with adjusted risk parameters
"""
from dataclasses import dataclass
from typing import Dict


@dataclass
class PhaseConfig:
    """Configuration for a trading phase"""
    phase_number: int
    starting_capital: float
    target_capital: float
    max_position_size: float  # As decimal (0.4 = 40%)
    conviction_threshold: int  # Score out of 100
    stop_loss_pct: float  # As decimal (0.1 = 10%)
    max_drawdown_pct: float  # As decimal (0.2 = 20%)


# 14 phases from $100 to $1,000,000
PHASE_CONFIGS = {
    1: PhaseConfig(
        phase_number=1,
        starting_capital=100,
        target_capital=200,
        max_position_size=0.40,  # 40% max
        conviction_threshold=75,
        stop_loss_pct=0.10,  # 10%
        max_drawdown_pct=0.20  # 20%
    ),
    2: PhaseConfig(
        phase_number=2,
        starting_capital=200,
        target_capital=400,
        max_position_size=0.40,
        conviction_threshold=75,
        stop_loss_pct=0.10,
        max_drawdown_pct=0.20
    ),
    3: PhaseConfig(
        phase_number=3,
        starting_capital=400,
        target_capital=800,
        max_position_size=0.35,  # Start reducing risk
        conviction_threshold=78,  # Higher threshold
        stop_loss_pct=0.10,
        max_drawdown_pct=0.18
    ),
    4: PhaseConfig(
        phase_number=4,
        starting_capital=800,
        target_capital=1600,
        max_position_size=0.35,
        conviction_threshold=78,
        stop_loss_pct=0.10,
        max_drawdown_pct=0.18
    ),
    5: PhaseConfig(
        phase_number=5,
        starting_capital=1600,
        target_capital=3200,
        max_position_size=0.30,
        conviction_threshold=80,
        stop_loss_pct=0.08,
        max_drawdown_pct=0.15
    ),
    6: PhaseConfig(
        phase_number=6,
        starting_capital=3200,
        target_capital=6400,
        max_position_size=0.30,
        conviction_threshold=80,
        stop_loss_pct=0.08,
        max_drawdown_pct=0.15
    ),
    7: PhaseConfig(
        phase_number=7,
        starting_capital=6400,
        target_capital=12800,
        max_position_size=0.25,
        conviction_threshold=82,
        stop_loss_pct=0.08,
        max_drawdown_pct=0.12
    ),
    8: PhaseConfig(
        phase_number=8,
        starting_capital=12800,
        target_capital=25600,
        max_position_size=0.25,
        conviction_threshold=82,
        stop_loss_pct=0.08,
        max_drawdown_pct=0.12
    ),
    9: PhaseConfig(
        phase_number=9,
        starting_capital=25600,
        target_capital=51200,
        max_position_size=0.20,
        conviction_threshold=85,
        stop_loss_pct=0.06,
        max_drawdown_pct=0.10
    ),
    10: PhaseConfig(
        phase_number=10,
        starting_capital=51200,
        target_capital=102400,
        max_position_size=0.20,
        conviction_threshold=85,
        stop_loss_pct=0.06,
        max_drawdown_pct=0.10
    ),
    11: PhaseConfig(
        phase_number=11,
        starting_capital=102400,
        target_capital=204800,
        max_position_size=0.15,
        conviction_threshold=88,
        stop_loss_pct=0.05,
        max_drawdown_pct=0.08
    ),
    12: PhaseConfig(
        phase_number=12,
        starting_capital=204800,
        target_capital=409600,
        max_position_size=0.15,
        conviction_threshold=88,
        stop_loss_pct=0.05,
        max_drawdown_pct=0.08
    ),
    13: PhaseConfig(
        phase_number=13,
        starting_capital=409600,
        target_capital=819200,
        max_position_size=0.10,  # Very conservative
        conviction_threshold=90,  # Very high threshold
        stop_loss_pct=0.05,
        max_drawdown_pct=0.06
    ),
    14: PhaseConfig(
        phase_number=14,
        starting_capital=819200,
        target_capital=1000000,  # Goal!
        max_position_size=0.10,
        conviction_threshold=90,
        stop_loss_pct=0.05,
        max_drawdown_pct=0.06
    ),
}


def get_phase_config(phase_number: int) -> PhaseConfig:
    """
    Get configuration for a specific phase
    
    Args:
        phase_number: Phase number (1-14)
        
    Returns:
        PhaseConfig object for that phase
    """
    if phase_number not in PHASE_CONFIGS:
        raise ValueError(f"Invalid phase number: {phase_number}. Must be 1-14.")
    
    return PHASE_CONFIGS[phase_number]


def get_all_phases() -> Dict[int, PhaseConfig]:
    """Get all phase configurations"""
    return PHASE_CONFIGS


def calculate_total_journey() -> Dict:
    """Calculate statistics for the entire journey"""
    return {
        'total_phases': 14,
        'starting_capital': 100,
        'target_capital': 1000000,
        'total_multiplier': 10000,  # 100x to get to $1M
        'average_phase_duration_estimate': '1-4 weeks',
        'total_journey_estimate': '14-56 weeks'
    }