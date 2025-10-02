FROM python:3.9

RUN mkdir -p /log_listener

WORKDIR /log_listener

RUN mkdir -p data

COPY ./requirements.txt ./requirements.txt

RUN pip install --no-cache-dir --upgrade -r requirements.txt

RUN pip install  --verbose --no-cache-dir -i http://root:espresso113@192.168.68.125:8080/simple --trusted-host 192.168.68.125 comment_box_util


COPY . .

CMD ["python", "main.py"]