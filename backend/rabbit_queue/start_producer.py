"""
This module contains the function to send a message to the RabbitMQ job queue.
The message is sent to the job_queue and is consumed by the inference service.
"""

import json
import os
import time
from fastapi import FastAPI
import pika

app = FastAPI()

def send_message(message):
    """
    This function sends a message to the RabbitMQ job queue.
    It connects to the RabbitMQ server and sends the message to the job_queue.
    It has a retry mechanism to handle connection failures.
    """
    connection = None
    retries = 0
    max_retries = 10
    job_queue = os.getenv("JOB_QUEUE", "job_queue")

    while connection is None and retries < max_retries:
        try:
            print(f"Producer: Attempting to connect to RabbitMQ...")
            connection_params = pika.ConnectionParameters(host=os.getenv("RABBITMQ_HOST", "rabbitmq"))
            connection = pika.BlockingConnection(connection_params)
        except pika.exceptions.AMQPConnectionError:
            retries += 1
            wait_time = 2 ** retries
            print(f"Producer: Connection failed. Retrying...")
            time.sleep(wait_time)

    if connection is None:
        print("ERROR: Producer - Failed to connect to RabbitMQ.")
        return
    
    channel = connection.channel()
    channel.queue_declare(queue=job_queue, durable=True)
    
    print(f"Producer: Sending message to job queue...")
    channel.basic_publish(
        exchange="",
        routing_key=job_queue,
        body=json.dumps(message),
    )

    connection.close()
