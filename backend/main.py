"""
This is the main file for the FastAPI application. It sets up the FastAPI app, includes the routers, and starts the consumer thread.
"""

from threading import Thread
from rabbit_queue.start_consumer import start_consumer
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from routers import search, issue, hello_world, jobs
from prometheus_fastapi_instrumentator import Instrumentator
import logging
from multiprocessing import Queue
from logging_loki import LokiQueueHandler
import os

app = FastAPI()
instrumentator = Instrumentator().instrument(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(hello_world.router)
app.include_router(search.router)
app.include_router(issue.router)
app.include_router(jobs.router)
instrumentator.expose(app)


loki_endpoint = os.environ.get("LOKI_ENDPOINT", None)
if loki_endpoint is None:
    raise Exception("LOKI_ENDPOINT environment variable not set")
loki_logs_handler = LokiQueueHandler(
    Queue(-1),
    url=loki_endpoint,
    tags={"application": "backend"},
    version="1",
)

logger = logging.getLogger('fastapi_cli')
logger.addHandler(loki_logs_handler)
logger = logging.getLogger('uvicorn.access')
logger.addHandler(loki_logs_handler)
logger = logging.getLogger('uvicorn.error')
logger.addHandler(loki_logs_handler)

consumer_thread = Thread(target=start_consumer, daemon=True)
consumer_thread.start()
