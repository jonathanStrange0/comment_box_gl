FROM python:3.9-alpine

RUN mkdir -p /db_worker

WORKDIR /db_worker

COPY ./requirements.txt /db_worker/requirements.txt

RUN pip install --no-cache-dir --upgrade -r /db_worker/requirements.txt

RUN pip install  --verbose --no-cache-dir -i http://root:espresso113@192.168.68.125:8080/simple --trusted-host 192.168.68.125 comment_box_util


COPY ./.env /db_worker/.env

COPY . .

CMD ["python", "main.py"]