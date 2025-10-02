#!/bin/bash

multipass transfer ././docker-compose.prod.yml tn1:/home/ubuntu/comment_box/
# multipass transfer ././secrets/* tn1:/home/ubuntu/comment_box/secrets/
multipass transfer ././.env.production.local tn1:/home/ubuntu/comment_box/