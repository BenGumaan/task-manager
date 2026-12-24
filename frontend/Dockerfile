# ---- Stage 1: build the React app ----
FROM node:26-alpine AS build

WORKDIR /app

# First only the package files: while they stay the same, Docker reuses the npm ci step.
COPY package.json package-lock.json ./
RUN --mount=type=cache,target=/root/.npm npm ci

COPY . .
RUN npm run build


# ---- Stage 2: the image that runs ----
# Only nginx and the built files. Node.js and node_modules stay behind in stage 1.
FROM nginx:stable-alpine

# Line 1: install the newest security fixes of the Linux packages.
# Line 2 and 3: nginx normally starts as root. A normal user cannot write to /run and to the
# cache folder, so move the pid file to /tmp and give the cache folder to the user "nginx".
RUN apk upgrade --no-cache \
    && sed -i 's#^pid .*#pid /tmp/nginx.pid;#' /etc/nginx/nginx.conf \
    && chown -R nginx:nginx /var/cache/nginx

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html

# The number of the user "nginx". Kubernetes can check a number, but not a name.
USER 101

EXPOSE 8080
