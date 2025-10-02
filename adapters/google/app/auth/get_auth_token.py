import requests
import logging
logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s")


def get_auth_token(enterprise_id: str = None, slack_team_id: str = None, user_id: str = None):
    token_res = requests.post(
        f'http://db/token', json={'enterpriise_id': enterprise_id, 'team_id': slack_team_id, 'user_id': user_id})
    token_res = token_res.json()
    return token_res['access_token']
