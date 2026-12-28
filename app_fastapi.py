"""REST API FastAPI (ASGI), dijalankan dengan Uvicorn 1 worker."""
import asyncio

import uvicorn
from fastapi import FastAPI

from config import ENDPOINT, HOST, IO_DELAY_S, PAYLOAD, PORT

app = FastAPI()


@app.get(ENDPOINT)
async def get_data():
    await asyncio.sleep(IO_DELAY_S)  # I/O non-blocking
    return PAYLOAD


if __name__ == "__main__":
    uvicorn.run(app, host=HOST, port=PORT, workers=1, access_log=False, log_level="warning")
