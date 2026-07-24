#!/bin/bash
set -e

# Ensure /tmp exists and has full write access
mkdir -p /tmp
chmod 1777 /tmp

# Ensure Laravel storage and cache directories exist and are writable
if [ -d "/var/www/html/storage" ]; then
    mkdir -p /var/www/html/storage/framework/{sessions,views,cache} /var/www/html/storage/logs /var/www/html/bootstrap/cache
    chmod -R 777 /var/www/html/storage /var/www/html/bootstrap/cache
    chown -R www-data:www-data /var/www/html/storage /var/www/html/bootstrap/cache 2>/dev/null || true
fi

# Hand over process control to php-fpm
exec "$@"
