#!/bin/bash

# docker build -t gcr.io/comment-box-dev/comment_box_nextjs_test:latest -f ./admin/Dockerfile.prod ./admin
# docker build -t gcr.io/comment-box-dev/comment_box_landing_prod_test:latest -f ./landing/Dockerfile.prod ./landing
# docker build -t gcr.io/comment-box-dev/comment_box_db_prod_test:latest -f ./db_api/Dockerfile.prod ./db_api
# # docker build -t gcr.io/comment-box-dev/comment_box_proxy_test:latest -f ./nginx/Dockerfile.prod ./nginx
# docker build -t gcr.io/comment-box-dev/comment_box_google_prod_test:latest -f ./adapters/google/Dockerfile.prod ./adapters/google
# docker build -t gcr.io/comment-box-dev/comment_box_api_prod_test:latest -f ./slack_app/Dockerfile.prod ./slack_app

docker push gcr.io/comment-box-dev/comment_box_landing_prod_test:latest
docker push gcr.io/comment-box-dev/comment_box_db_prod_test:latest
docker push gcr.io/comment-box-dev/comment_box_proxy_test:latest
docker push gcr.io/comment-box-dev/comment_box_google_prod_test:latest
docker push gcr.io/comment-box-dev/comment_box_api_prod_test:latest
docker push gcr.io/comment-box-dev/comment_box_slack_worker_test:latest
docker push gcr.io/comment-box-dev/comment_box_db_worker_test:latest
docker push gcr.io/comment-box-dev/comment_box_google_worker_test:latest
docker push gcr.io/comment-box-dev/comment_box_rabbit_test:latest
docker push gcr.io/comment-box-dev/comment_box_ml_test:latest
docker push gcr.io/comment-box-dev/comment_box_tomahawk_worker_test:latest
docker push gcr.io/comment-box-dev/comment_box_log_listener_test:latest
docker push gcr.io/comment-box-dev/comment_box_fluentd_test:latest
