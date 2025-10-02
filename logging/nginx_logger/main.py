import tailer
import json
import aiohttp
import asyncio
import logging
import os

logging.basicConfig(
    format="%(asctime)s %(levelname)s %(filename)s:%(lineno)d: %(message)s",
    datefmt="%H:%M:%S",
    level=logging.INFO,
)
logger = logging.getLogger('__name__')


async def send_log_to_openobserve(openobserve_url, log_message):
    headers = {'Content-Type': 'application/json'}
    async with aiohttp.ClientSession() as session:
        async with session.post(openobserve_url, headers=headers, data=json.dumps(log_message)) as response:
            if response.status != 200:
                print(f'Failed to send log to OpenObserve: {await response.text()}')


async def tail_nginx_logs(log_file, openobserve_url):
    # if os.path.isfile(log_file):
    #     logger.info(f'Tailing nginx logs: {log_file}')
    #     with open(log_file) as f:
    #         logging.info(file.read())
    #     try:
    #         for line in tailer.follow(open(log_file)):
    #             log_message = json.loads(line)
    #             await send_log_to_openobserve(openobserve_url, log_message)
    #     except Exception as e:
    #         logger.error(f'Failed to tail nginx logs:\n{e}')
    # else:
    #     logger.debug(f'Log file not found: {log_file}')
    while True:
        pass

if __name__ == '__main__':
    asyncio.run(tail_nginx_logs('/var/log/nginx/access.log',
                'http://openobserve:5080/api/v1/ingest/logs'))
