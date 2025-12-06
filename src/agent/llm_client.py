"""
LLM Client - OpenAI Version (GPT-4)

INSTALLATION INSTRUCTIONS:
Save this as: src/agent/llm_client.py
(REPLACES the Anthropic version)

This handles all communication with OpenAI API:
- Sends prompts
- Receives structured JSON responses
- Parses decisions
"""
import openai
import json
from typing import Dict, Optional
from config.settings import settings


class LLMClient:
    """OpenAI API client for AI trading decisions"""
    
    def __init__(self):
        openai.api_key = settings.OPENAI_API_KEY
        self.model = settings.LLM_MODEL  # "gpt-4o" or "gpt-4o-mini"
        self.max_tokens = settings.LLM_MAX_TOKENS
        self.temperature = settings.LLM_TEMPERATURE
    
    async def get_completion(self, system_prompt: str, user_prompt: str) -> Optional[str]:
        """
        Get completion from OpenAI
        
        Args:
            system_prompt: System context/instructions
            user_prompt: User message/query
            
        Returns:
            GPT's response text
        """
        try:
            response = openai.chat.completions.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ]
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            print(f"❌ LLM Error: {e}")
            return None
    
    async def get_json_response(self, system_prompt: str, user_prompt: str) -> Optional[Dict]:
        """
        Get JSON-structured response from OpenAI
        
        Args:
            system_prompt: System context
            user_prompt: Query expecting JSON response
            
        Returns:
            Parsed JSON dictionary
        """
        try:
            # Add JSON format instruction to system prompt
            enhanced_system = system_prompt + "\n\nYou MUST respond with ONLY valid JSON. No other text."
            
            response = await self.get_completion(enhanced_system, user_prompt)
            
            if not response:
                return None
            
            # Clean response - remove markdown code blocks if present
            cleaned = response.strip()
            if cleaned.startswith("```json"):
                cleaned = cleaned[7:]
            if cleaned.startswith("```"):
                cleaned = cleaned[3:]
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3]
            cleaned = cleaned.strip()
            
            # Parse JSON
            return json.loads(cleaned)
            
        except json.JSONDecodeError as e:
            print(f"❌ JSON Parse Error: {e}")
            print(f"   Response was: {response[:200] if response else 'None'}...")
            return None
        except Exception as e:
            print(f"❌ Error getting JSON response: {e}")
            return None
    
    def test_connection(self) -> bool:
        """Test if API connection works"""
        try:
            response = openai.chat.completions.create(
                model=self.model,
                max_tokens=50,
                messages=[
                    {"role": "user", "content": "Say 'Connected!' if you can hear me."}
                ]
            )
            return "Connected" in response.choices[0].message.content
        except Exception as e:
            print(f"❌ API Connection Failed: {e}")
            return False