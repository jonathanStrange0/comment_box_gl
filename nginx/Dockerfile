FROM nginx

# RUN rm /var/log/nginx/access.log /var/log/nginx/error.log

# RUN touch /var/log/nginx/access.log /var/log/nginx/error.log

COPY nginx.conf.dev /etc/nginx/conf.d/default.conf

USER root

# RUN chmod 644 /var/log/nginx/*

CMD ["nginx", "-g", "daemon off;"]
