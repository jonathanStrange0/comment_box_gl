from app.database.models.vote import VoteTable
from app.database.models.user import UserTable
from app.routers.errors.error_messages import http_parameter_exception, http_not_found_exception, http_already_exists_exception, http_error_exception

from fastapi import APIRouter, Request, Depends
from fastapi.responses import RedirectResponse
from app.schemas.db_schema import Vote
from app.auth.authz import authz
from app.auth.http_auth_exception import http_auth_exception

import json
import uuid
from datetime import datetime
import os
import logging
from dotenv import load_dotenv

# current_filename = os.path.basename(__file__).rsplit('.', 1)[0]
# logging.basicConfig(filename=current_filename + '.log', level=logging.DEBUG)
logging.basicConfig(level=logging.DEBUG,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")


load_dotenv()

router = APIRouter()

# TODO: add try/catch logic
# TODO: return correct status codes


@router.get('/user/vote/{user_id}')
def read_by_user(user_id: str, authz_id: str = Depends(authz)):
    """
        List all comments for a single user
    """

    # check for parameters
    if not user_id:
        return http_parameter_exception(parameter="user_id")
    if not authz_id:
        return http_auth_exception()

    try:

        # begin authz
        # get user info from db
        user_table = UserTable()
        user = user_table.find(id=user_id)
        # check authz
        if user and user[0].enterpriseId != authz_id:
            return http_auth_exception()
        # end authz

        # get votes from db
        # instantiate vote table class
        vote_table = VoteTable()
        votes = vote_table.find(userId=user_id)
        # return list of votes
        if votes:
            return [vote.__dict__ for vote in votes]
        else:
            return []
    except Exception as e:
        return e


@router.get('/vote/{id}')
def read_by_vote(id: str, authz_id: str = Depends(authz)):
    """
        Read from database
    """

    # check for parameters
    if not id:
        return http_parameter_exception(parameter="id")
    if not authz_id:
        return http_auth_exception()

    # get vote from db
    # instantiate vote table class
    vote_table = VoteTable()
    vote = vote_table.find(id=id)

    logging.info(f"vote: {vote}")

    # begin authz
    # get user info from db
    user_table = UserTable()
    user = user_table.find(id=vote[0].userId)
    # check authz
    if user and user[0].enterpriseId != authz_id:
        return http_auth_exception()
    # end authz

    # return vote if there is a match
    if vote:
        return vote[0].__dict__
    else:
        return http_not_found_exception(resource=f"vote {id}")


@router.post('/vote')
def create(vote: Vote, authz_id: str = Depends(authz)):

    # logging.info(f'Vote: {vote}')

    # begin authz
    # get user info from db
    user_table = UserTable()
    user = user_table.find(id=vote.user_id)
    # check authz
    if user and user[0].enterpriseId != authz_id:
        return http_auth_exception()
    # end authz

    # instantiate vote table class
    vote_table = VoteTable()
    # check if vote already exists
    existing_vote = vote_table.find(
        userId=vote.user_id, vote=vote.vote)
    logging.info(f"existing_vote: {existing_vote}")
    if existing_vote:
        raise http_already_exists_exception(resource="vote")
    # create vote
    new_vote = vote_table.DynamicClass(
        id=uuid.uuid4().hex,
        vote=vote.vote,
        vote_category=vote.category,
        userId=vote.user_id,
        createdAt=datetime.utcnow(),
        updatedAt=datetime.utcnow()
    )

    # copy vote object to dict
    result = new_vote.__dict__.copy()
    logging.info(f"result: {result}")
    # add vote to db
    vote_table.add(new_vote)
    # return vote

    return result


@router.put('/vote/{id}')
def update_record(id: str, vote: Vote, authz_id: str = Depends(authz)):

    # instantiate vote table class
    vote_table = VoteTable()
    # check if vote already exists
    existing_vote = vote_table.find(id=id)
    if not existing_vote:
        raise http_not_found_exception(resource=f"vote with id: {id}")

    existing_vote = existing_vote[0]

    # begin authz
    # get user info from db
    user_table = UserTable()
    user = user_table.find(id=existing_vote.userId)
    # check authz
    if user and user[0].enterpriseId != authz_id:
        return http_auth_exception()
    # end authz

    # update vote
    for key in vote.dict(exclude_unset=True).keys():
        setattr(existing_vote, key, getattr(vote, key))

    # copy vote object to dict
    result = existing_vote.__dict__.copy()
    # save the updated vote
    vote_table.update(existing_vote)
    # return vote
    return result


@router.delete('/vote/{id}')
def delete_record(id: str, authz_id: str = Depends(authz)):

    # check for parameters
    if not id:
        return http_parameter_exception(parameter="id")
    if not authz_id:
        return http_auth_exception()

    # instantiate vote table class
    vote_table = VoteTable()
    # get vote
    vote = vote_table.find(id=id)
    # check if vote exists
    if not vote:
        raise http_not_found_exception(resource=f"vote with id: {id}")

    # begin authz
    # get user info from db
    user_table = UserTable()
    user = user_table.find(id=vote[0].userId)
    # check authz
    if user and user[0].enterpriseId != authz_id:
        return http_auth_exception()
    # end authz

    # delete vote
    vote_table.delete(vote[0])

    return f'Comment object {id} deleted successfully.'
