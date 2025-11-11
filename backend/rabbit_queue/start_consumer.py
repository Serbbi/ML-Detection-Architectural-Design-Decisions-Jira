"""
This module contains the code for the RabbitMQ consumer.
The consumer listens to the job_done_queue(predictions from the inference service) and processes the messages.
"""

import asyncio
import json
import os
import time
import pika
from routers.jobs import process_message_and_respond

def process_message(queue, method, _, body):
    """
    This function is called when a message is received from the job_done_queue. 
    It simply calls the function to process the message, respond and then acknowledges the message.
    """
    asyncio.run(process_message_and_respond(json.loads(body)))
    queue.basic_ack(delivery_tag=method.delivery_tag)

def start_consumer():
    """
    This function starts the RabbitMQ consumer.
    It connects to the RabbitMQ server and listens to the job_done_queue.
    It has a retry mechanism to handle connection failures.
    """
    connection = None
    retries = 0
    max_retries = 10
    job_done_queue = os.getenv("JOB_DONE_QUEUE", "job_done_queue")
    rabbitmq_host = os.getenv("RABBITMQ_HOST", "rabbitmq")

    while connection is None and retries < max_retries:
        try:
            print(f"Consumer: Attempting to connect to RabbitMQ...")
            connection_params = pika.ConnectionParameters(host=rabbitmq_host)
            connection = pika.BlockingConnection(connection_params)
        except pika.exceptions.AMQPConnectionError:
            retries += 1
            wait_time = 2 ** retries
            print("Consumer: Connection failed. Retrying...")
            time.sleep(wait_time)

    if connection is None:
        print("ERROR: Consumer - Failed to connect to RabbitMQ.")
        return

    channel = connection.channel()
    channel.queue_declare(queue=job_done_queue, durable=True)

    channel.basic_consume(queue=job_done_queue, on_message_callback=process_message)
    print("Consumer: Waiting for jobs...")
    channel.start_consuming()