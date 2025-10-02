# Install dependencies only when needed
FROM node:16-alpine3.16 AS deps
# Check https://github.com/nodejs/docker-node/tree/b4117f9333da4138b03a546ec926ef50a31506c3#nodealpine to understand why libc6-compat might be needed.
RUN apk add --no-cache libc6-compat

WORKDIR /app

RUN apk update && apk --no-cache add shadow \
  gcc \ 
  musl-dev \
  autoconf \
  automake \
  make \
  libtool \ 
  nasm \
  tiff \
  jpeg \
  zlib \
  zlib-dev \
  file \
  pkgconf \
  openssl \
  && rm -rf /var/cache/apk/*

# Install dependencies based on the preferred package manager
COPY package.json yarn.lock* package-lock.json* pnpm-lock.yaml* ./


RUN \
  if [ -f yarn.lock ]; then yarn --frozen-lockfile; \
  elif [ -f package-lock.json ]; then npm ci; \
  elif [ -f pnpm-lock.yaml ]; then yarn global add pnpm && pnpm i; \
  else echo "Lockfile not found." && exit 1; \
  fi

# Rebuild the source code only when needed
FROM node:16-alpine3.16  AS builder


WORKDIR /app

COPY --from=deps /app/node_modules ./node_modules

COPY . .

ENV NODE_ENV development

# RUN addgroup --system --gid 1001 nodejs
# RUN adduser --system --uid 1001 nextjs

RUN npx prisma generate

# RUN addgroup --system --gid 1001 jonathan
# RUN adduser --system --uid 1001 jonathan
# RUN chown -R nextjs:nodejs .

USER root

# set inotify and start the node application, replace yar with your command


EXPOSE 3000

RUN cat /proc/sys/fs/inotify/max_user_watches

CMD npm run dev
