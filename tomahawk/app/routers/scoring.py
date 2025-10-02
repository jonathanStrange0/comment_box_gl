from fastapi import APIRouter, Request, Depends, HTTPException, status
from app.schemas.schema import ScoreReqBody, ScoreResBody
import logging, json, os
import aiohttp
from app.auth.authz import authz
from app.rabbitmq_connection import RabbitMQConnection

router = APIRouter()

logging.basicConfig(level=logging.DEBUG,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")


@router.post("/score", status_code=201)
async def score(score: ScoreReqBody, request: Request, auth_id: str = Depends(authz)):
    # begin authz
    # TODO: add authz
    logging.info(f'auth header: {request.headers["Authorization"]}')
    if not request.headers["Authorization"]:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
        )
    # end authz
    body = score.dict()
    logging.info(f"body: {json.dumps(body, indent=4)}")
    auth_header = {"Authorization": f'{request.headers["Authorization"]}'}

    comments = []

    try:
        # get all exisitng comments from db
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"http://db/comment",
                headers=auth_header,
            ) as comments_res:
                comments = await comments_res.json()
                logging.info(f"comments response: {comments}")

        # send message to rabbitmq for scoring each comment against the comment in ScoreReqBody
        # make rabbitmq connection
        con = RabbitMQConnection(
            amqp_url=os.environ.get("RABBITMQ_URL"),
            exchange_name="scoring",
            exchange_type="direct",
            queue_name="scoring",
        )

        await con.connect()

        # build message
        message = json.dumps(
            {
                "comment_id": score.comment_id,
                "token": request.headers["Authorization"],
                "slack_user_id": score.slack_user.get('slackUserId'),
                "slack_team_id": score.slack_user.get('teamId')
            }
        )

        # send message
        await con.publish(message=message, routing_key="scoring")

        # close connection
        await con.close()

        # LOG: event, scoring comment

        return {"message": "Comment is being scored"}

    except Exception as e:
        logging.error(e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not score comment",
        )
