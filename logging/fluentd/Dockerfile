FROM fluent/fluentd:v1.12-debian-1

USER root

RUN apt update && apt install -y build-essential ruby-dev zlib1g-dev libxml2-dev

COPY ./conf/fluent.conf /fluentd/etc/fluent.conf

# RUN ["gem", "install", "fluent-plugin-out-http"]
# RUN ["gem", "install", "fluent-plugin-multiline-parser"]
# # # RUN ["gem", "install", "fluent-plugin-nginx"]

# RUN buildDeps="sudo make gcc g++ libc-dev" \
#  && apt-get update \
#  && apt-get install -y --no-install-recommends $buildDeps \
#  && sudo gem install thread_safe \
#  && sudo gem install fluent-plugin-multiline-parser \
#  && sudo gem sources --clear-all \
#  && SUDO_FORCE_REMOVE=yes \
#     apt-get purge -y --auto-remove \
#                   -o APT::AutoRemove::RecommendsImportant=false \
#                   $buildDeps \
#  && rm -rf /var/lib/apt/lists/* \
#  && rm -rf /tmp/* /var/tmp/* /usr/lib/ruby/gems/*/cache/*.gem

USER fluent

# # # CMD ["chown", "-R", "fluent:fluent", "/var/log/nginx"]
# # # CMD ["whoami"]

# FROM fluent/fluent-bit

# CMD ["/fluent-bit/bin/fluent-bit -i nginx_metrics -h","&&", "/fluent-bit/bin/fluent-bit", "-c", "/fluent-bit/etc/fluent-bit.conf"]

# CMD ["/fluent-bit/bin/fluent-bit", "-c", "/fluent-bit/etc/fluent-bit.conf"]