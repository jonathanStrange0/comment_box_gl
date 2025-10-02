#
FROM python:3.9

RUN mkdir -p /tomahawk

WORKDIR /tomahawk

COPY ./requirements.txt /tomahawk/requirements.txt

RUN pip install --no-cache-dir --upgrade -r /tomahawk/requirements.txt

RUN pip install  --verbose --no-cache-dir -i http://root:espresso113@192.168.68.125:8080/simple --trusted-host 192.168.68.125 comment_box_util


COPY ./app /tomahawk/app

CMD ["uvicorn", "app.main:app","--reload", "--proxy-headers", "--root-path", "/ml","--host", "0.0.0.0", "--port", "80"]