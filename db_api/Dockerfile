#
FROM python:3.9

RUN mkdir -p /db

COPY ./requirements.txt /db/requirements.txt

WORKDIR /db

COPY ./.env /db/.env

RUN pip install --no-cache-dir --upgrade -r /db/requirements.txt

RUN pip install  --verbose --no-cache-dir -i http://root:espresso113@192.168.68.125:8080/simple --trusted-host 192.168.68.125 comment_box_util


COPY ./app /db/app

CMD ["uvicorn", "app.main:app","--reload", "--proxy-headers", "--root-path", "/db","--host", "0.0.0.0", "--port", "80"]