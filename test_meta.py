import sys
sys.path.insert(0, '.')
from ai_client import AIClient, create_ai_client

# Test Meta provider
client = create_ai_client('meta', 'test-key')
print('Provider:', client.provider.name)
print('Model:', client.PROVIDERS.get("meta", (None, None, ""))[2])
print('OK')