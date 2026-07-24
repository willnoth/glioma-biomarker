FROM php:8.5-fpm-alpine

# Install helper script for PHP extensions
ADD https://github.com/mlocati/docker-php-extension-installer/releases/latest/download/install-php-extensions /usr/local/bin/

RUN chmod +x /usr/local/bin/install-php-extensions && \
    install-php-extensions \
    @composer \
    pdo_pgsql \
    pdo_mysql \
    bcmath \
    zip \
    gd \
    intl \
    redis

# Install runtime tools
RUN apk add --no-cache \
    bash \
    curl \
    git \
    nodejs \
    npm

# Copy custom PHP configuration
COPY php-custom.ini /usr/local/etc/php/conf.d/custom.ini

# Copy entrypoint script
COPY entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh

WORKDIR /var/www/html

EXPOSE 9000

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
CMD ["php-fpm"]
