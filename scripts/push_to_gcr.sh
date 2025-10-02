#!/bin/bash

# docker build -t gcr.io/comment-box-dev/comment_box_nextjs:latest -f ./admin/Dockerfile.prod ./admin
# docker build -t gcr.io/comment-box-dev/comment_box_landing_prod:latest -f ./landing/Dockerfile.prod ./landing
# docker build -t gcr.io/comment-box-dev/comment_box_db_prod:latest -f ./db_api/Dockerfile.prod ./db_api
# # docker build -t gcr.io/comment-box-dev/comment_box_proxy:latest -f ./nginx/Dockerfile.prod ./nginx
# docker build -t gcr.io/comment-box-dev/comment_box_google_prod:latest -f ./adapters/google/Dockerfile.prod ./adapters/google
# docker build -t gcr.io/comment-box-dev/comment_box_api_prod:latest -f ./slack_app/Dockerfile.prod ./slack_app

docker push gcr.io/comment-box-dev/comment_box_landing_prod:latest
docker push gcr.io/comment-box-dev/comment_box_db_prod:latest
docker push gcr.io/comment-box-dev/comment_box_proxy 
docker push gcr.io/comment-box-dev/comment_box_google_prod:latest
docker push gcr.io/comment-box-dev/comment_box_api_prod:latest
docker push gcr.io/comment-box-dev/comment_box_slack_worker:latest
docker push gcr.io/comment-box-dev/comment_box_db_worker:latest
docker push gcr.io/comment-box-dev/comment_box_google_worker:latest
docker push gcr.io/comment-box-dev/comment_box_rabbit_prod:latest
docker push gcr.io/comment-box-dev/comment_box_ml_prod:latest
docker push gcr.io/comment-box-dev/comment_box_tomahawk_worker_prod:latest
docker push gcr.io/comment-box-dev/comment_box_log_listener_prod:latest
docker push gcr.io/comment-box-dev/comment_box_fluentd_prod:latest
