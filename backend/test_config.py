import sys
sys.path.insert(0, '.')
from config import get_settings
s = get_settings()
print('LLM_PROVIDER:', s.llm_provider)
print('GEMINI_MODEL:', s.gemini_model)
print('GEMINI_API_KEY exists:', bool(s.gemini_api_key))
print('OPENAI_API_KEY exists:', bool(s.openai_api_key))