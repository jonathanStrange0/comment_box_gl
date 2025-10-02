import logging
from comment_box_util.logging.RabbitLogHandler import RabbitMQHandler
from fastapi.openapi.utils import get_openapi
from dotenv import load_dotenv
from app.routers import google_auth_router, enterprise_router, slack_user_router, slack_auth_router, user_router, comment_router, vote_router, api_key_router, token_router, score_router
import os
import json
from typing import Union
from fastapi import FastAPI, Depends, Request, status, Response
from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# current_filename = os.path.basename(__file__).rsplit('.', 1)[0]
logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")

# rabbit_handler = RabbitMQHandler(
#     amqp_url=os.environ.get("RABBITMQ_URL") or "amqp://guest:guest@rabbitmq)",
#     exchange="logging",
#     queue="logging",
# )


logger = logging.getLogger(__name__)

# logger.addHandler(rabbit_handler)  # add rabbitmq handler to logger


load_dotenv()

app = FastAPI()




# @app.middleware('http')
# async def check_auth_header(request: Request, call_next):
#     logging.info('printing from middleware \n\n\n')
#     logging.info(f'path: {request.url.path}')

#     allow = ['/db/openapi.json','/db/docs']
#     if request.url.path in allow:
#         response = await call_next(request)
#         return response

#     if request.headers.get('Authorization'):
#         response = await call_next(request)
#     else:
#         response = Response()
#         response.status_code = status.HTTP_401_UNAUTHORIZED
    
#     return response

# @app.middleware("http")
# async def log_requests(request: Request, call_next):
#     # Logging the incoming request
#     # logger = logging.getLogger()
#     # req = await request.json()
#     logger.info("Incoming request:", request)
#     # logger.info("Incoming request:", req)

#     # Proceed with the request and get the response
#     response = await call_next(request)

#     # Logging the response
#     logger.info(f"Response: {response.status_code}")

#     return response


app.include_router(token_router.router, tags=['Authz'])
app.include_router(enterprise_router.router, tags=['Enterprise'])
app.include_router(api_key_router.router, tags=['Enterprise'])
app.include_router(user_router.router, tags=['User'])
app.include_router(google_auth_router.router, tags=['Google'])
app.include_router(comment_router.router, tags=['Comment'])
app.include_router(slack_user_router.router, tags=['Slack'])
app.include_router(slack_auth_router.router, tags=['Slack'])
app.include_router(vote_router.router, tags=['Votes'])
app.include_router(score_router.router, tags=['Scoring'])

####### Generate the openapi schema and save to file 
schema =  get_openapi(title="Comment Box Database API",
            version="0.0.1",
            description="The set of endpoints that allow access to the database",
            routes=app.routes)
with open('/db/app/db_api_spec.json', 'w') as f:
    logging.info(type(schema))
    schema = json.dumps(schema, indent=4)
    f.write(schema)
# print(schema)
# @app.get("/")
# def read_root():
#     return {"Hello": "World"}


# @app.get("/items/{item_id}")
# def read_item(item_id: int, q: Union[str, None] = None):
#     return {"item_id": item_id, "q": q}
