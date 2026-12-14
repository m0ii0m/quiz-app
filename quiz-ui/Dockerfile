# Stage 1: build the Vue/Vite bundle
FROM node:26.15.0-alpine3.25 AS build

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .

# The API is served on the same domain under /api (Traefik routing, locally and on the server)
ENV VITE_API_URL=/api

RUN npm run build

# Stage 2: static files served by unprivileged nginx (listens on 8080)
FROM nginxinc/nginx-unprivileged:1.31.7-alpine3.24
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 8080
