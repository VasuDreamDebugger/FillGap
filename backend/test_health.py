import httpx
import asyncio
import time

async def test_health():
    url = "http://127.0.0.1:8000/health"
    print(f"Testing {url}...")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, timeout=30.0)
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.json()}")
    except Exception as e:
        print(f"Connection failed: {e}")

if __name__ == "__main__":
    # Give server a moment to start
    time.sleep(10)
    asyncio.run(test_health())
