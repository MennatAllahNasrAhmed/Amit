services:
  glucocare:
    build: .
    ports: ["8000:8000"]
    env_file: .env          # copy .env.example to .env and set SECRET_KEY
    restart: unless-stopped
    read_only: true
    tmpfs: ["/tmp"]
    cap_drop: ["ALL"]
    security_opt: ["no-new-privileges:true"]
