

# import json
# import pika

# from app.core.rabbitmq import (
#     get_connection,
#     QUEUE_NAME
# )

# from app.services.review_processor import (
#     process_review
# )
# from app.services.settings import is_hitl_enabled

# def callback(
#     channel,
#     method,
#     properties,
#     body
# ):

#     try:

#         message = json.loads(
#             body.decode()
#         )

#         print(
#             "Processing:",
#             message["review_id"]
#         )

#         process_review(message)

#         channel.basic_ack(
#             delivery_tag=method.delivery_tag
#         )

#     except Exception as e:

#         print(
#             "Worker error:",
#             e
#         )

#         channel.basic_nack(
#             delivery_tag=method.delivery_tag,
#             requeue=False
#         )


# def start_worker():

#     connection = get_connection()

#     channel = connection.channel()

#     channel.queue_declare(
#         queue=QUEUE_NAME,
#         durable=True
#     )

#     channel.basic_qos(
#         prefetch_count=1
#     )

#     channel.basic_consume(
#         queue=QUEUE_NAME,
#         on_message_callback=callback
#     )

#     print(
#         "Review worker started..."
#     )

#     channel.start_consuming()


# if __name__ == "__main__":

#     start_worker()

import json
import pika

from app.core.rabbitmq import (
    get_connection,
    QUEUE_NAME,
)

from app.services.review_processor import (
    process_review,
)


def callback(
    channel,
    method,
    properties,
    body,
):
    try:
        message = json.loads(
            body.decode()
        )

        print(
            "Processing:",
            message["review_id"],
        )

        process_review(message)

        channel.basic_ack(
            delivery_tag=method.delivery_tag
        )

    except Exception as e:

        print(
            "Worker error:",
            e,
        )

        channel.basic_nack(
            delivery_tag=method.delivery_tag,
            requeue=False,
        )


def start_worker():

    connection = get_connection()

    channel = connection.channel()

    channel.queue_declare(
        queue=QUEUE_NAME,
        durable=True,
    )

    channel.basic_qos(
        prefetch_count=1
    )

    channel.basic_consume(
        queue=QUEUE_NAME,
        on_message_callback=callback,
    )

    print(
        "Review worker started..."
    )

    channel.start_consuming()


if __name__ == "__main__":
    start_worker()