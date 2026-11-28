# Étape 1 : build du bundle Vue/Vite
FROM node:lts-alpine AS build

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .

# L'API est servie sur le même domaine sous /api (routage Traefik, en local comme sur le serveur)
ENV VITE_API_URL=/api

RUN npm run build

# Étape 2 : fichiers statiques servis par nginx
FROM nginx:alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
