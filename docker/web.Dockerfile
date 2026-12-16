# Next.js web UI. /api is proxied to the job service; the target is fixed at build time
# because Next.js compiles rewrites into the build.
FROM node:22-slim AS build
WORKDIR /web
ARG SPECDRIFT_API=http://service:8080
ENV SPECDRIFT_API=$SPECDRIFT_API NEXT_TELEMETRY_DISABLED=1
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM node:22-slim
WORKDIR /web
ENV NODE_ENV=production NEXT_TELEMETRY_DISABLED=1
COPY --from=build /web ./
USER node
EXPOSE 3000
CMD ["npx", "next", "start", "--hostname", "0.0.0.0", "--port", "3000"]
