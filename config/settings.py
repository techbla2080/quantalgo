"""
Configuration settings for autonomous crypto trading bot

UPDATED FOR OPENAI API

INSTALLATION INSTRUCTIONS:
REPLACE your existing config/settings.py with this file!
"""
import os
from typing import Dict
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass
class PhaseConfig:
    """Configuration for each doubling phase"""
    phase_number: int
    capital_range_min: float
    capital_range_max: float
    max_position_size: float
    max_open_positions: int
    default_stop_loss: float
    conviction_threshold: int
    target_timeframe_weeks: str
    risk_level: str


class Settings:
    """Global settings"""
    
    # API Keys
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")  # NEW!
    BINANCE_API_KEY = os.getenv("BINANCE_API_KEY", "")
    BINANCE_API_SECRET = os.getenv("BINANCE_API_SECRET", "")
    
    # Exchange
    EXCHANGE_NAME = "binance"
    USE_TESTNET = os.getenv("USE_TESTNET", "true").lower() == "true"
    BASE_CURRENCY = "USDT"
    
    # Core Parameters
    INITIAL_CAPITAL = float(os.getenv("INITIAL_CAPITAL", "100"))
    TARGET_MULTIPLIER = 10000
    TOTAL_PHASES = 14
    
    # Risk
    MAX_DRAWDOWN = 0.25
    MAX_DAILY_LOSS = 0.10
    
    # Loop Frequencies (seconds)
    MAIN_DECISION_LOOP = 900
    RISK_CHECK_LOOP = 60
    SCANNER_LOOP = 7200
    REFLECTION_LOOP = 14400
    
    # LLM - UPDATED FOR OPENAI
    LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")  # or "gpt-4o" for more power
    LLM_MAX_TOKENS = 4000
    LLM_TEMPERATURE = 0.7
    
    # Storage
    DATABASE_PATH = "./data/trading_bot.db"
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE = "./logs/bot.log"
    
    # 14 Phase Configurations
    PHASES: Dict[int, PhaseConfig] = {
        1: PhaseConfig(1, 100, 200, 0.40, 3, 0.15, 75, "2-4", "aggressive"),
        2: PhaseConfig(2, 200, 400, 0.38, 3, 0.14, 75, "2-4", "aggressive"),
        3: PhaseConfig(3, 400, 800, 0.35, 3, 0.13, 76, "2-4", "aggressive"),
        4: PhaseConfig(4, 800, 1600, 0.33, 4, 0.12, 76, "2-4", "moderate-aggressive"),
        5: PhaseConfig(5, 1600, 3200, 0.30, 4, 0.11, 77, "2-5", "moderate-aggressive"),
        6: PhaseConfig(6, 3200, 6400, 0.28, 4, 0.10, 77, "2-5", "moderate"),
        7: PhaseConfig(7, 6400, 12800, 0.25, 4, 0.10, 78, "3-5", "moderate"),
        8: PhaseConfig(8, 12800, 25600, 0.23, 5, 0.09, 78, "3-5", "moderate"),
        9: PhaseConfig(9, 25600, 51200, 0.20, 5, 0.08, 79, "3-6", "moderate-conservative"),
        10: PhaseConfig(10, 51200, 102400, 0.18, 5, 0.08, 80, "3-6", "moderate-conservative"),
        11: PhaseConfig(11, 102400, 204800, 0.15, 5, 0.07, 81, "4-6", "conservative"),
        12: PhaseConfig(12, 204800, 409600, 0.13, 5, 0.06, 82, "4-8", "conservative"),
        13: PhaseConfig(13, 409600, 819200, 0.12, 5, 0.06, 83, "4-8", "very-conservative"),
        14: PhaseConfig(14, 819200, 2000000, 0.10, 5, 0.05, 85, "4-12", "very-conservative"),
    }
    
    @classmethod
    def get_phase_config(cls, portfolio_value: float) -> PhaseConfig:
        """Get phase config based on portfolio value"""
        for phase_num in range(1, cls.TOTAL_PHASES + 1):
            phase = cls.PHASES[phase_num]
            if phase.capital_range_min <= portfolio_value < phase.capital_range_max:
                return phase
        return cls.PHASES[cls.TOTAL_PHASES]
    
    @classmethod
    def get_phase_number(cls, portfolio_value: float) -> int:
        """Get current phase number"""
        return cls.get_phase_config(portfolio_value).phase_number


settings = Settings()