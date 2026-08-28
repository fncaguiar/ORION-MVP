import httpx, asyncio, os
from dotenv import load_dotenv
load_dotenv('C:/Users/fncag/Desktop/PROJETOS PYTHON/ORION/orion-mvp/.env')
api_key = os.getenv('ELEVENLABS_API_KEY')

async def list_voices():
    async with httpx.AsyncClient(timeout=30) as c:
        resp = await c.get('https://api.elevenlabs.io/v1/voices', headers={'xi-api-key': api_key})
        data = resp.json()
        for v in data.get('voices', []):
            print(f"{v['name']} | {v['voice_id']} | category={v.get('category','?')}")

asyncio.run(list_voices())