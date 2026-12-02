$env:GIT_COMMIT = git rev-parse --short HEAD; docker compose up --build -d
GIT_COMMIT=$(git rev-parse --short HEAD) docker compose up --build -d