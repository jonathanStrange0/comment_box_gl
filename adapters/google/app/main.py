from typing import Union
from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi
import os, json

from app.routers import auth_router, sheets_router

from dotenv import load_dotenv
load_dotenv()

import logging
logging.basicConfig(level=logging.DEBUG,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")


import os
os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'



app = FastAPI()

app.include_router(auth_router.router, tags=['Oauth'])
app.include_router(sheets_router.router, tags=['Sheets'])


####### Generate the openapi schema and save to file 
schema =  get_openapi(title="Comment Box Google Adapter API",
            version="0.0.1",
            description="The set of endpoints that allow access to google's oauthed applications",
            routes=app.routes)
with open('/google/app/google_api_spec.json', 'w') as f:
    # logging.info(type(schema))
    schema = json.dumps(schema, indent=4)
    f.write(schema)

# @app.get("/")
# def read_root():
#     return {"Hello": "World"}


# @app.get("/items/{item_id}")
# def read_item(item_id: int, q: Union[str, None] = None):
#     return {"item_id": item_id, "q": q}
