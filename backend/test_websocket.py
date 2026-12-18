import asyncio
import websockets
async def test():
    async with websockets.connect(
        "ws://127.0.0.1:8000/ws/jobs"
    ) as socket:
        message = await asyncio.wait_for(
            socket.recv(),
            timeout=10
        )
        print(message)
asyncio.run(test())
