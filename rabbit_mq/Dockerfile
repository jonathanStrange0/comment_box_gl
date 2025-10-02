FROM rabbitmq:3.9.11-management-alpine

COPY rabbitmq.conf /etc/rabbitmq/rabbitmq.conf

# ENV RABBITMQ_HOST=comment_box_rabbitmq

EXPOSE 5672 15672

RUN rabbitmq-plugins enable rabbitmq_management
# RUN rabbitmq-plugins enable --offline rabbitmq_management
