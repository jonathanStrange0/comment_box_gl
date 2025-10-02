from pydantic import BaseModel
from typing import Union


class Message(BaseModel):
    """
    the shape of a message needed to post to a slack thread
    """

    comment: Union[dict, None] = None
    value: Union[str, None] = None
    customers: Union[list, None] = None
    userId: Union[str, None] = None
    team: Union[dict, None] = None
    message_channel: Union[str, None] = None
    message_ts: Union[str, None] = None
    token: Union[str, None] = None
    sheets_res: Union[dict, None] = None

class ScoreMessage(BaseModel):
    token: Union[str, None] 
    target: Union[dict, None]
    scores: Union[list, None]
    summary: Union[dict, None]

class UserMessage(BaseModel):
    user_data: Union[dict, None] = None
    token: Union[str, None] = None
    type: Union[str, None] = None