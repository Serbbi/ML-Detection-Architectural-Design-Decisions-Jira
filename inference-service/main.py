"""
This is the main file for the inference service. It starts a FastAPI server and a Kafka consumer in separate threads.
"""

import os
from model.consumer import start_consumer
from fastapi import FastAPI
from threading import Thread
from prometheus_fastapi_instrumentator import Instrumentator
import logging
from multiprocessing import Queue
from logging_loki import LokiQueueHandler

app = FastAPI()

@app.get("/")
def read_root():
    return {"Hello": "World"}

instrumentator = Instrumentator().instrument(app)
instrumentator.expose(app)

loki_endpoint = os.environ.get("LOKI_ENDPOINT", None)
if loki_endpoint is None:
    raise Exception("LOKI_ENDPOINT environment variable not set")
loki_logs_handler = LokiQueueHandler(
    Queue(-1),
    url=loki_endpoint,
    tags={"application": "inference"},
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