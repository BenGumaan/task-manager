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
# "unprivileged" is an nginx image that runs as a normal user, on port 8080.
FROM nginxinc/nginx-unprivileged:stable-alpine

COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 8080
