from pydantic import BaseModel
from typing import Union


class User(BaseModel):
    """
    the client object used in database
    """

    name: Union[str, None] = None
    email: Union[str, None] = None
    emailVerified: Union[bool, None] = None
    image: Union[str, None] = None
    admin: Union[bool, None] = False
    # comments: Union[str, None] = None
    enterpriseId: Union[str, None] = None


class Enterprise(BaseModel):
    """
    the client object used in database
    """

    name: Union[str, None]
    email: Union[str, None]
    logo: Union[str, None]
    feedbackPrompts: Union[list, None]
    googleSheetOutputId: Union[str, None]
    slackOutputChannel: Union[str, None]
    slackTeamId: Union[str, None]


class Comment(BaseModel):
    """
    the client object used in database
    """

    # id: Union[str, None]
    comment: Union[dict, None]
    value: Union[float, None]
    customers: list = []
    userId: Union[str, None]
    enterpriseId: Union[str, None]
    commentUrl: Union[str, None]
    commentTS: Union[str, None]
    commentChannel: Union[str, None]


class SlackUser(BaseModel):
    """
    the client object used in database
    """

    authObject: Union[dict, None]
    teamId: Union[str, None]
    teamName: Union[str, None]
    botId: Union[str, None]
    botUserId: Union[str, None]
    accessToken: Union[str, None]
    slackUserId: Union[str, None]
    userId: Union[str, None]
    outputChannel: Union[str, None]


class SlackAuth(BaseModel):
    """
    Global access to the slack details that matter
    """

    authObject: Union[dict, None] = None
    teamId: Union[str, None] = None
    teamName: Union[str, None] = None
    botId: Union[str, None] = None
    botUserId: Union[str, None] = None
    accessToken: Union[str, None] = None
    slackUserId: Union[str, None] = None
    outputChannel: Union[str, None] = None
    enterpriseId: Union[str, None] = None


class GoogleUser(BaseModel):
    """
    A record of the google oauth2 auth object for each user who's added google.
    """

    # id: Union[str, None]
    authObject: Union[dict, None]
    # createdAt: Union[float, None]
    # updatedAt:  Union[str, None]
    googleSheetId: Union[str, None]
    # enterprise_id: Union[str, None]


class GoogleAuth(BaseModel):
    """
    A record of the google oauth2 auth object for each user who's added google.
    """

    # id: Union[str, None]
    authObject: Union[dict, None]
    # createdAt: Union[float, None]
    # updatedAt:  Union[str, None]
    googleSheetId: Union[str, None]
    # enterprise_id: Union[str, None]


class Vote(BaseModel):
    """_summary_

    Args:
        BaseModel (_type_): _description_
    """

    vote: Union[str, None] = None
    category: Union[str, None] = None
    user_id: Union[str, None] = None


class TokenData(BaseModel):
    team_id: Union[str, None] = None
    user_id: Union[str, None] = None
    enterprise_id: Union[str, None] = None


class Token(BaseModel):
    access_token: str
    token_type: str
    enterprise_id: str

class CommentScore(BaseModel):
    target_id: Union[str, None] = None
    comparison_id: Union[str, None] = None
    score: Union[float, None] = None
    