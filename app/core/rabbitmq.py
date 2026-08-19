# # app/queue/rabbitmq.py

# import os
# import json
# import pika


# RABBITMQ_URL = os.getenv(
#     "RABBITMQ_URL",
#     "amqp://guest:guest@localhost:5672/"
# )

# QUEUE_NAME = "review_processing"


# def get_connection():

#     parameters = pika.URLParameters(
#         RABBITMQ_URL
#     )

#     return pika.BlockingConnection(
#         parameters
#     )


# def publish_review(review):

#     connection = get_connection()

#     channel = connection.channel()

#     channel.queue_declare(
#         queue=QUEUE_NAME,
#         durable=True
#     )

#     message = json.dumps(review)

#     channel.basic_publish(
#         exchange="",
#         routing_key=QUEUE_NAME,
#         body=message,
#         properties=pika.BasicProperties(
#             delivery_mode=2
#         )
#     )

#     connection.close()

import os
import json
import pika


RABBITMQ_URL = os.getenv(
    "RABBITMQ_URL",
    "amqp://guest:guest@localhost:5672/"
)

QUEUE_NAME = "review_processing"


def get_connection():

    parameters = pika.URLParameters(
        RABBITMQ_URL
    )

    return pika.BlockingConnection(
        parameters
    )


def publish_review(review):

    connection = get_connection()

    try:
        channel = connection.channel()

        channel.queue_declare(
            queue=QUEUE_NAME,
            durable=True
        )

        message = json.dumps(review)

        channel.basic_publish(
            exchange="",
            routing_key=QUEUE_NAME,
            body=message,
            properties=pika.BasicProperties(
                delivery_mode=2
            )
        )

    finally:
        connection.close()