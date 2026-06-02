FROM node:18-alpine

WORKDIR /app

# Install dependencies first for better caching
COPY package*.json ./
RUN npm install

# Copy the rest of the application
COPY . .

# Expose port
EXPOSE 3000

# The command is overridden by docker-compose.yml, but we provide a default
CMD ["npm", "run", "dev"]
