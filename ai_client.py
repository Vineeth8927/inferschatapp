# ai_client.py
# Adapter that supports OpenAI, Cloudflare Workers AI REST, or a mock mode.
import os
import json
import httpx
from typing import Any

AI_PROVIDER = os.getenv('AI_PROVIDER', 'mock').lower()

class AIClient:
    def __init__(self):
        self.provider = AI_PROVIDER
        if self.provider == 'openai':
            self.key = os.getenv('OPENAI_API_KEY')
        elif self.provider == 'cloudflare':
            self.account = os.getenv('WORKERS_ACCOUNT_ID')
            self.token = os.getenv('WORKERS_AI_API_TOKEN')
        else:
            self.key = None

    async def call_llm(self, prompt: str) -> Any:
        """Return either a dict {'text':..., 'meta':{...}} or plain text depending on provider."""
        if self.provider == 'openai':
            return await self._call_openai(prompt)
        if self.provider == 'cloudflare':
            return await self._call_cloudflare(prompt)
        return self._mock_response(prompt)

    async def _call_openai(self, prompt: str):
        api_key = self.key
        if not api_key:
            raise Exception('OPENAI_API_KEY not set')
        url = 'https://api.openai.com/v1/chat/completions'
        headers = {'Authorization': f'Bearer {api_key}', 'Content-Type': 'application/json'}
        payload = {
            'model': 'gpt-4o-mini',  # user can change
            'messages': [{'role':'system','content':'You are a helpful assistant.'},
                         {'role':'user','content': prompt}],
            'max_tokens': 512,
            'temperature': 0.2
        }
        async with httpx.AsyncClient(timeout=30.0) as client:
            r = await client.post(url, headers=headers, json=payload)
            r.raise_for_status()
            data = r.json()
            text = data['choices'][0]['message']['content']
            # try to parse JSON metadata if present
            meta = {}
            return {'text': text, 'meta': meta}

    async def _call_cloudflare(self, prompt: str):
        account = self.account
        token = self.token
        if not account or not token:
            raise Exception('WORKERS_ACCOUNT_ID or WORKERS_AI_API_TOKEN not set')
        model = '@cf/meta/llama-3.3-70b-instruct-fp8-fast'
        url = f'https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/{model}'
        payload = {'prompt': prompt, 'max_tokens': 512, 'temperature': 0.2}
        headers = {'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'}
        async with httpx.AsyncClient(timeout=30.0) as client:
            r = await client.post(url, headers=headers, json=payload)
            r.raise_for_status()
            data = r.json()
            # response location may vary; defensive extraction
            text = data.get('result', {}).get('response') or data.get('output') or json.dumps(data)
            return {'text': text, 'meta': {}}

    def _mock_response(self, prompt: str):
        # produce a plausible assistant reply and short metadata
        reply = f"Echo (mock): I received your prompt of {len(prompt)} characters.\nAnswer: This is a mock response."
        meta = {'intent': 'mock_echo', 'summary': reply[:120]}
        return {'text': reply, 'meta': meta}
