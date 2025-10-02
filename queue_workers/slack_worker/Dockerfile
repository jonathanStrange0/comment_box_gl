FROM python:3.9-alpine

RUN mkdir -p /slack_worker

WORKDIR /slack_worker

COPY ./requirements.txt /slack_worker/requirements.txt

RUN pip install --no-cache-dir --upgrade -r /slack_worker/requirements.txt

COPY ./.env /slack_worker/.env

RUN pip install  --verbose --no-cache-dir -i http://root:espresso113@192.168.68.125:8080/simple --trusted-host 192.168.68.125 comment_box_util


COPY . .

CMD ["python", "adapter_worker_slack.py"]