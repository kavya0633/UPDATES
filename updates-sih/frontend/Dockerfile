FROM node:20-slim

WORKDIR /app

COPY package.json ./
RUN npm install

COPY . .

ENV NEXT_TELEMETRY_DISABLED=1

EXPOSE 3000

# Using `next dev` (not a production build) so the SIH demo environment stays
# fast to iterate on. Swap to `npm run build && npm run start` for a real
# production deployment.
CMD ["npm", "run", "dev"]
