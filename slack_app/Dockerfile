#
FROM python:3.9

RUN mkdir -p /slack

WORKDIR /slack

RUN apt-get update &&  apt-get install -y locales

RUN sed -i -e 's/# en_US.UTF-8 UTF-8/en_US.UTF-8 UTF-8/'        /etc/locale.gen \
    && sed -i -e 's/# pt_BR.UTF-8 UTF-8/pt_BR.UTF-8 UTF-8/' /etc/locale.gen \
    && locale-gen


COPY ./slack_app/requirements.txt /slack/requirements.txt

COPY ./slack_app/.pypirc /slack/.pypirc


# COPY ./comment_box_util/dist/comment_box_util-0.0.1-py3-none-any.whl /slack/

RUN pip install --no-cache-dir --upgrade -r /slack/requirements.txt

RUN pip install  --verbose --no-cache-dir -i http://root:espresso113@192.168.68.125:8080/simple --trusted-host 192.168.68.125 comment_box_util

COPY ./slack_app/.env /slack/.env

# COPY ../comment_box_util/dist/ /slack/comment_box_util

# RUN pip install --no-cache-dir --upgrade /slack/comment_box_util/*

COPY ./slack_app/app /slack/app

CMD ["uvicorn", "app.main:app","--reload", "--proxy-headers", "--root-path", "/slack","--host", "0.0.0.0", "--port", "80"]