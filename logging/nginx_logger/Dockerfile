FROM python:3.9-alpine

RUN mkdir -p /nginx_logger

WORKDIR /nginx_logger

COPY ./requirements.txt /nginx_logger/requirements.txt

RUN pip install --no-cache-dir --upgrade -r /nginx_logger/requirements.txt

RUN pip install  --verbose --no-cache-dir -i http://root:espresso113@192.168.68.125:8080/simple --trusted-host 192.168.68.125 comment_box_util

COPY . .

CMD ["python", "main.py"]