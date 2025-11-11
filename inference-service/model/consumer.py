"""
This module is responsible for consuming messages from the job queue, processing them and sending the results back to the job done queue.
"""

import json
import os
import time
import pika
from model.predict import predictIssue

job_done_queue = os.getenv("JOB_DONE_QUEUE", "job_done_queue")
job_queue = os.getenv("JOB_QUEUE", "job_queue")
rabbitmq_host = os.getenv("RABBITMQ_HOST", "rabbitmq")

def process_message_and_respond(consumer_messages: dict):
    print("Processing message...")
    for issue in consumer_messages:
        print(f"Processing issue {issue.get('id')}...")
        prediction = predictIssue(issue)
        print("Predicted")
        if isinstance(prediction, dict) and "error" in prediction:
            response = {
                "id": issue.get("id"),
                "hasADDs": "false",
                "status": "failed"
            }
        else:
            response = {
                "id": issue.get("id"),
                "hasADDs": 'true' if prediction == 1 else 'false',
                "status": "completed"
            }
        send_return_classifications(json.dumps([response]))


def process_message(queue, method, _, body):
    try:
        process_message_and_respond(json.loads(body))
        queue.basic_ack(delivery_tag=method.delivery_tag)
    except Exception as e:
        print(f"Error processing message: {e}")

def send_return_classifications(result):
    connection_params = pika.ConnectionParameters(host=rabbitmq_host)
    connection = pika.BlockingConnection(connection_params)
    channel = connection.channel()
    channel.queue_declare(queue=job_done_queue, durable=True)
    print(f"Responding to job queue with result: {result}")

    channel.basic_publish(
        exchange="",
        routing_key=job_done_queue,
        body=result,
    )
    connection.close()

def start_consumer():
    print("Consumer: Starting consumer...")
    connection = None
    retries = 0
    max_retries = 10

    while connection is None and retries < max_retries:
        try:
            print("Consumer: Attempting to connect to RabbitMQ...")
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
    channel.queue_declare(queue=job_queue, durable=True)
    channel.basic_consume(queue=job_queue, on_message_callback=process_message)
    print(f"Consumer: Waiting for jobs...")
    channel.start_consuming()