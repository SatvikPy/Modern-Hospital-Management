FROM node:22-alpine AS builder

WORKDIR /workspace

RUN corepack enable && corepack prepare pnpm@latest --activate

COPY package.json pnpm-lock.yaml pnpm-workspace.yaml tsconfig.base.json tsconfig.json ./
COPY artifacts/hospital-management/package.json ./artifacts/hospital-management/
COPY lib/api-client-react/package.json ./lib/api-client-react/
COPY lib/api-spec/package.json ./lib/api-spec/
COPY lib/api-zod/package.json ./lib/api-zod/
COPY lib/db/package.json ./lib/db/
COPY scripts/package.json ./scripts/

RUN pnpm install --frozen-lockfile --ignore-scripts

COPY artifacts/hospital-management ./artifacts/hospital-management
COPY lib/api-client-react ./lib/api-client-react

RUN pnpm --filter @workspace/hospital-management build

FROM nginx:1.27-alpine

COPY artifacts/hospital-management/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=builder /workspace/artifacts/hospital-management/dist/public /usr/share/nginx/html

EXPOSE 80
