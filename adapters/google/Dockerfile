#
FROM python:3.9

RUN mkdir -p /google

WORKDIR /google

COPY ./requirements.txt /google/requirements.txt

RUN pip install --no-cache-dir --upgrade -r /google/requirements.txt

RUN pip install  --verbose --no-cache-dir -i http://root:espresso113@192.168.68.125:8080/simple --trusted-host 192.168.68.125 comment_box_util

COPY ./.env /google/.env

COPY ./app /google/app

CMD ["uvicorn", "app.main:app","--reload", "--proxy-headers", "--root-path", "/google","--host", "0.0.0.0", "--port", "80"]