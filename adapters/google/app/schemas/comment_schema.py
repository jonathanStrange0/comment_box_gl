from pydantic import BaseModel
from typing import Union


class Comment(BaseModel):
    """"

        All the details necessary to add a comment to a google sheet
    """
    title: Union[str,None]
    message: Union[str,None]
    customers: Union[list,None]
    reporter: Union[str,None]
    value: Union[float,None]
    