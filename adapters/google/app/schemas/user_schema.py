from pydantic import BaseModel
from typing import Union


class User(BaseModel):
    """
        the client object used in database
    """
    user_id: Union[str, None] = None

    user_slack_id: Union[str, None] = None

