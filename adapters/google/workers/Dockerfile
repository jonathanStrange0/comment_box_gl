FROM python:3.9-alpine

RUN mkdir -p /google_worker

WORKDIR /google_worker

COPY ./requirements.txt /google_worker/requirements.txt

RUN pip install --no-cache-dir --upgrade -r /google_worker/requirements.txt
COPY ./.env /google_worker/.env

RUN pip install  --verbose --no-cache-dir -i http://root:espresso113@192.168.68.125:8080/simple --trusted-host 192.168.68.125 comment_box_util

COPY . .

CMD ["python", "adapter_worker_google.py"]