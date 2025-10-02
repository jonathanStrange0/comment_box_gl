import aiohttp
from app.auth.get_auth_token import get_auth_token
import os, json
import logging
from app.workers.rabbitmq_connection import RabbitMQConnection


logging.basicConfig(level=logging.DEBUG,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")


async def log_vote(category, vote, user_id):
    logging.info(f"Vote info: {vote}, {category}, {user_id}")
    token = ""
    auth_header = {}
    vote_dic = {"vote": vote, "category": category, "user_id": user_id}
    try:
        token, _ = await get_auth_token(user_id=user_id)
        auth_header = {"Authorization": f"Bearer {token}"}
    except Exception as e:
        logging.error(e)
        return

    try:

        connection = RabbitMQConnection(
            amqp_url=os.environ.get("RABBITMQ_URL") or "amqp://guest:guest@rabbitmq)",
            exchange_name="db",
            exchange_type="direct",
            queue_name="db",
        )
        await connection.connect()

        message = json.dumps({"vote_dict": vote_dic, "auth_header": auth_header})

        await connection.publish(message=message, routing_key="record_vote")
        await connection.close()
        logging.info(" [x] Sent %r" % json.dumps(json.loads(message), indent=4))

    except Exception as e:
        logging.error(f"Error recording vote: {e}")
