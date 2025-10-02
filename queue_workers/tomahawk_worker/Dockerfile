# FROM python:3.9-alpine

# RUN apk add gcompat

# RUN mkdir -p /tomahawk_worker

# WORKDIR /tomahawk_worker

# COPY ./requirements.txt /tomahawk_worker/requirements.txt

# RUN pip install --no-cache-dir --upgrade -r /tomahawk_worker/requirements.txt


# RUN pip install torch --index-url https://download.pytorch.org/whl/cpu
# # RUN pip3 install transaformers
# RUN pip install -U sentence-transformers



# COPY . .

# CMD ["python", "main.py"]

FROM ubuntu:22.04

RUN apt update

RUN apt install python3.11 python3-full -y   && \
    apt install python3-pip -y

RUN mkdir -p /tomahawk_worker

WORKDIR /tomahawk_worker

# RUN python3.11 -m venv venv

COPY ./requirements.txt /tomahawk_worker/requirements.txt

RUN pip install torch --index-url https://download.pytorch.org/whl/cpu

RUN pip install --no-cache-dir --upgrade -r /tomahawk_worker/requirements.txt

RUN pip install  --verbose --no-cache-dir -i http://root:espresso113@192.168.68.125:8080/simple --trusted-host 192.168.68.125 comment_box_util


# RUN pip install transformers

# RUN pip install -U sentence-transformers
# COPY ./.env /tomahawk_worker/.env

COPY . .

CMD ["python3", "main.py"]