# Production Deployment Guide for Hungry Ho

This guide provides best practices for deploying Hungry Ho to production with SEO optimization and security hardening.

## Table of Contents
1. Pre-Deployment Checklist
2. Environment Configuration
3. Database Setup
4. Static Files & CDN
5. Security Configuration
6. Performance Optimization
7. SEO Configuration
8. Monitoring & Logging
9. Backup & Recovery

---

## 1. Pre-Deployment Checklist

### Security
- [ ] Change SECRET_KEY in .env
- [ ] Set DEBUG=False
- [ ] Configure ALLOWED_HOSTS
- [ ] Enable HTTPS/SSL certificate
- [ ] Set up firewall rules
- [ ] Configure CORS properly
- [ ] Enable CSRF protection
- [ ] Set secure cookies (HttpOnly, Secure, SameSite)

### Database
- [ ] Migrate to PostgreSQL (from SQLite)
- [ ] Set up database backups
- [ ] Configure connection pooling
- [ ] Run database migrations
- [ ] Create database user with limited permissions

### Performance
- [ ] Enable compression (GZip)
- [ ] Configure caching (Redis)
- [ ] Set up CDN for static files
- [ ] Enable CSS/JS minification
- [ ] Configure lazy loading for images
- [ ] Set up rate limiting

### SEO
- [ ] Configure robots.txt
- [ ] Set up XML sitemap
- [ ] Configure meta tags
- [ ] Submit sitemap to Google Search Console
- [ ] Set up Google Analytics
- [ ] Configure canonical URLs
- [ ] Implement Schema.org structured data

---

## 2. Environment Configuration

### Copy and Configure .env
```bash
cp .env.example .env
# Edit .env with your production values
```

### Essential Variables
```bash
SECRET_KEY=<generate-new-key>
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
DB_ENGINE=django.db.backends.postgresql
DB_NAME=hungryho_db
DB_USER=hungryho_user
DB_PASSWORD=<secure-password>
```

---

## 3. Database Setup

### PostgreSQL Installation
```bash
# Ubuntu/Debian
sudo apt-get install postgresql postgresql-contrib

# Create database
sudo -u postgres createdb hungryho_db

# Create user
sudo -u postgres createuser hungryho_user
sudo -u postgres psql -c "ALTER USER hungryho_user WITH PASSWORD 'secure_password';"

# Grant privileges
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE hungryho_db TO hungryho_user;"
```

### Run Migrations
```bash
python manage.py migrate
python manage.py createsuperuser
```

### Backup Configuration
```bash
# Daily backup script (add to crontab)
0 2 * * * /path/to/backup_db.sh
```

---

## 4. Static Files & CDN

### Collect Static Files
```bash
python manage.py collectstatic --noinput --clear
```

### AWS S3 Configuration (Optional)
```bash
pip install boto3 django-storages

# Update INSTALLED_APPS: 'storages'
# Configure in .env: USE_S3=True, AWS credentials
```

### Cache Busting
```python
# Django automatically handles cache busting with:
STATICFILES_STORAGE = 'django.contrib.staticfiles.storage.ManifestStaticFilesStorage'
```

---

## 5. Security Configuration

### SSL/TLS Certificate
```bash
# Using Let's Encrypt with Certbot
sudo apt-get install certbot python3-certbot-nginx
sudo certbot certonly --nginx -d yourdomain.com -d www.yourdomain.com
```

### Django Settings
```python
# .env configuration ensures:
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
SECURE_HSTS_SECONDS=31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS=True
SECURE_HSTS_PRELOAD=True
```

### Firewall Rules (UFW)
```bash
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

---

## 6. Performance Optimization

### Caching with Redis
```bash
# Install Redis
sudo apt-get install redis-server

# Update .env
CACHE_BACKEND=django.core.cache.backends.redis.RedisCache
CACHE_LOCATION=redis://127.0.0.1:6379/1
```

### Compression
```python
# Already configured in settings.py
MIDDLEWARE += ['django.middleware.gzip.GZipMiddleware']
```

### Connection Pooling
```python
# Already configured in settings.py for production
DATABASES['default']['CONN_MAX_AGE'] = 600
```

---

## 7. SEO Configuration

### Robots.txt
```
# Already provided in project root
# Make sure sitemap URL is correct in robots.txt
```

### Google Search Console
1. Verify domain ownership
2. Submit sitemap.xml
3. Monitor coverage and errors
4. Configure preferred domain

### XML Sitemap
```python
# Add to INSTALLED_APPS: 'django.contrib.sites'
# Create sitemap view (included in urls.py)
# Ensure SITE_ID = 1 in settings.py
```

### Meta Tags
All meta tags are configured in base.html template with:
- Open Graph tags for social sharing
- Twitter Card tags
- Canonical URLs
- Schema.org structured data

---

## 8. Monitoring & Logging

### Sentry (Error Tracking)
```bash
pip install sentry-sdk

# Configure in .env
SENTRY_DSN=https://your-key@sentry.io/project-id
```

### Google Analytics
```html
<!-- Already included in base.html -->
<!-- Configure GOOGLE_ANALYTICS_ID in .env -->
```

### Application Logging
```bash
# Logs are stored in logs/ directory
# Configure log rotation in settings.py
# Monitor logs: tail -f logs/hungryho.log
```

---

## 9. Backup & Recovery

### Database Backup Script
```bash
#!/bin/bash
# /path/to/backup_db.sh

BACKUP_DIR="/backups/hungryho"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
DB_NAME="hungryho_db"
DB_USER="hungryho_user"

mkdir -p $BACKUP_DIR

# Create database backup
pg_dump -U $DB_USER -h localhost $DB_NAME | gzip > $BACKUP_DIR/db_backup_$TIMESTAMP.sql.gz

# Keep only last 30 days of backups
find $BACKUP_DIR -name "db_backup_*.sql.gz" -mtime +30 -delete

echo "Backup completed: $BACKUP_DIR/db_backup_$TIMESTAMP.sql.gz"
```

### Media Files Backup
```bash
# S3 backup if using AWS
aws s3 sync s3://your-bucket /local/backup/path

# Or tar backup
tar -czf /backups/media_backup_$(date +%Y%m%d).tar.gz /path/to/media/
```

### Restore Database
```bash
# Restore from backup
gunzip < backup.sql.gz | psql -U hungryho_user -h localhost hungryho_db
```

---

## Deployment Commands Summary

```bash
# 1. Pull latest code
git pull origin main

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run migrations
python manage.py migrate

# 4. Collect static files
python manage.py collectstatic --noinput

# 5. Clear cache
python manage.py shell -c "from django.core.cache import cache; cache.clear()"

# 6. Restart services
sudo systemctl restart gunicorn hungryho
sudo systemctl restart nginx

# 7. Verify deployment
curl https://yourdomain.com
```

---

## Monitoring Dashboard

### Check Service Status
```bash
# Gunicorn
sudo systemctl status gunicorn hungryho

# Nginx
sudo systemctl status nginx

# Redis
redis-cli ping

# Database
psql -U hungryho_user -h localhost -d hungryho_db -c "SELECT 1;"
```

### View Logs
```bash
# Application logs
tail -f logs/hungryho.log

# Nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log

# Gunicorn logs
sudo journalctl -u gunicorn hungryho -f
```

---

## Performance Benchmarks

After deployment, you should aim for:
- **Page Load Time**: < 2 seconds
- **Time to First Byte (TTFB)**: < 200ms
- **Largest Contentful Paint (LCP)**: < 2.5s
- **Cumulative Layout Shift (CLS)**: < 0.1
- **Database Queries per Request**: < 10
- **API Response Time**: < 500ms

Monitor these using:
- Google PageSpeed Insights
- Lighthouse
- New Relic or Datadog
- Django Debug Toolbar (dev only)

---

## Troubleshooting

### 500 Errors
```bash
# Check logs
tail -f logs/hungryho.log

# Check database connection
python manage.py dbshell

# Check migrations
python manage.py showmigrations
```

### High Memory Usage
```bash
# Check process
top -p $(pgrep -f gunicorn)

# Restart
sudo systemctl restart gunicorn hungryho
```

### Static Files Not Loading
```bash
# Recollect static files
python manage.py collectstatic --noinput --clear

# Check permissions
sudo chown -R www-data:www-data /path/to/staticfiles/
sudo chmod -R 755 /path/to/staticfiles/
```

---

## Next Steps

1. Monitor application performance
2. Set up automated backups
3. Configure CDN for static files
4. Implement analytics
5. Set up monitoring alerts
6. Create incident response procedures
7. Plan regular security audits

For questions or issues, refer to Django documentation:
https://docs.djangoproject.com/en/stable/howto/deployment/
