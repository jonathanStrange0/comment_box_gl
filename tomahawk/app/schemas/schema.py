from pydantic import BaseModel
from typing import Union

class ScoreReqBody(BaseModel):
    """wrapper for what the request body of a score request should look like.


    """
    comment_id: Union[str, None] = None
    slack_user: Union[dict, None] = None

class ScoreResBody(BaseModel):
    """wrapper for what the response body of a score request should look like.

    """
    scores: Union[dict, None] = None
    comment_id: Union[str, None] = None