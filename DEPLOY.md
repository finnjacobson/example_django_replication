# Deployment — Django + Gunicorn + Nginx on EC2 with RDS MySQL

Single-host deploy: one EC2 instance running Docker Compose, pointing at an
existing AWS RDS MySQL database. HTTP only (no TLS).

---

## 0. Prerequisites

On the **EC2 instance**:
- Docker Engine + `docker compose` plugin installed
- Security group allows inbound TCP **80** from the internet (or your CIDR)
- Outbound access to the RDS endpoint on TCP **3306**
- `git`, `mysql-client`, and `gzip` available (for the one-time DB import)

On **RDS**:
- MySQL 8.x instance reachable from the EC2 security group
- A DB user with privileges to create/own the target database

---

## 1. Get the code onto the EC2 instance

```bash
# SSH into the EC2 instance, then:
cd /opt   # or wherever you want the app to live
git clone <YOUR_GITHUB_REPO_URL> dbfightfire
cd dbfightfire
```

If the repo is private, either use an SSH deploy key or a short-lived HTTPS
token. Avoid storing long-lived credentials on the host.

---

## 2. Transfer the SQL dump

The `*.sql.gz` file is **not** in the repo (it's too large and contains data).
Copy it from your workstation:

```bash
# From your local machine:
scp dbfightfire_2025_12_27_14_08.sql.gz ec2-user@<EC2_HOST>:/opt/dbfightfire/
```

---

## 3. Configure environment

```bash
cp .env.example .env
# Edit .env and set at minimum:
#   DJANGO_SECRET_KEY   — a fresh random string
#   DJANGO_ALLOWED_HOSTS — the EC2 public DNS / domain
#   DB_HOST             — the RDS endpoint
#   DB_NAME / DB_USER / DB_PASSWORD — the RDS database + credentials
#   Any other third-party integration keys your deployment uses
nano .env
```

> `.env` is git-ignored — do **not** commit it.

---

## 4. One-time: import the SQL dump into RDS

Run this **once**, before the first `docker compose up`:

```bash
chmod +x import_db.sh
./import_db.sh dbfightfire_2025_12_27_14_08.sql.gz
```

The script:
1. Sources `.env` for the `DB_*` variables
2. Pings RDS to verify connectivity
3. Creates the target database if it doesn't exist
4. Streams the gzipped dump directly into `mysql`

If `mysql` isn't installed on the host:

```bash
# Amazon Linux 2023
sudo dnf install -y mariadb105
# Ubuntu/Debian
sudo apt-get install -y default-mysql-client
```

---

## 5. Start the application

```bash
docker compose up -d --build
```

This builds the `web` image, starts Redis, runs the entrypoint (wait-for-db →
migrate → collectstatic), and starts Gunicorn behind Nginx on port 80.

Check health:

```bash
docker compose ps
docker compose logs -f web
curl -I http://localhost/
```

Visit `http://<EC2_PUBLIC_DNS>/` in a browser.

---

## 6. Create a Django superuser (first time only)

```bash
docker compose exec web python manage.py createsuperuser
```

---

## 7. Ongoing operations

```bash
# View logs
docker compose logs -f web
docker compose logs -f nginx

# Restart a single service
docker compose restart web

# Pull latest code and redeploy
git pull
docker compose up -d --build

# Run an arbitrary Django command
docker compose exec web python manage.py <command>

# Stop everything
docker compose down

# Stop and remove volumes (DESTRUCTIVE — wipes static/media/redis)
docker compose down -v
```

---

## Troubleshooting

**`web` container exits with `DB_HOST is required`** — `.env` isn't being
loaded. Confirm the file exists next to `docker-compose.yml` and has no
Windows line endings (`dos2unix .env`).

**Entrypoint stuck on "MySQL not ready yet"** — RDS security group isn't
allowing the EC2 instance, or the credentials are wrong. From the EC2 host:
```bash
mysql -h "$DB_HOST" -u "$DB_USER" -p"$DB_PASSWORD" -e "SELECT 1"
```

**502 Bad Gateway from Nginx** — `web` crashed after startup. Check:
```bash
docker compose logs web
```

**Static files 404** — The `static_volume` is populated by `collectstatic`
during the entrypoint. If it's empty, run manually:
```bash
docker compose exec web python manage.py collectstatic --noinput
```

**Need to re-import the DB** — Drop and re-run:
```bash
mysql -h "$DB_HOST" -u "$DB_USER" -p"$DB_PASSWORD" \
    -e "DROP DATABASE \`$DB_NAME\`;"
./import_db.sh dbfightfire_2025_12_27_14_08.sql.gz
```

**Celery / MQTT workers** — Not included in this compose file (per deployment
spec). If you need them, add `celery` / `celery-beat` / `mqtt_listener`
services that reuse the same image with a different `command`.
