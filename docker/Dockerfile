# syntax=docker/dockerfile:1@sha256:572cebbc2b15e6f84c077742952674889cb63cd5e9b80abdffcbe587b6f19183
ARG APP=ml
ARG ENGINE=fpm
ARG FPM=php:8.4.19-fpm-bookworm@sha256:7b0f2acae67bd1678a12abcb359023c4e4fd168a87f4704f5a75c96f0a5406d5
ARG FRANKEN=dunglas/frankenphp:1.12.1-php8.4-bookworm@sha256:668afd9d0b5faeab7cacdfb4950bf5302190d917e0b5993bcd66011cf5560a38
FROM composer:2.10.2@sha256:d020706319701a44468968321dccd0fce6620190159a7a9ec195d78e6e971c71 AS composer
FROM ${FPM} AS source-base
WORKDIR /app
FROM source-base AS ml
ADD --checksum=sha256:43e6ac3d22b4dca184e5ac0d9ff1b634a3bcbccc65332cba0a77df1bd1264a4a https://codeload.github.com/MonkeysCloud/MonkeysLegion-Skeleton/tar.gz/82f44813aa3eaca348315b88b77039cefc95890b /tmp/skeleton.tar.gz
RUN tar --strip-components=1 -xzf /tmp/skeleton.tar.gz --wildcards '*/app/*' '*/config/*' '*/public/*' '*/resources/*' '*/src/*' \
    && rm /tmp/skeleton.tar.gz \
    && sed -i 's/supports_credentials/allow_credentials/' config/cors.mlc \
    && sed -i '/CSRF_ENABLED/d; /CSRF_MODE/d; /Stateful CSRF/d; /cookie_name  = "csrf_token"/d; /token_length = 32/d; /CSRF_SECURE_COOKIE/d' config/security.mlc
COPY apps/ml/overlay/ /app/
COPY apps/ml/composer.* /app/
FROM source-base AS laravel
COPY apps/laravel/ /app/
FROM source-base AS symfony
COPY apps/symfony/ /app/
FROM source-base AS fixture
COPY bench/shared.php bench/page.php bench/seed.php /bench/
RUN php /bench/seed.php && chmod 0444 /bench/fixture.sqlite && rm /bench/seed.php
FROM ${APP} AS app-source
FROM composer AS installed
ARG APP
ENV COMPOSER_ALLOW_SUPERUSER=1 COMPOSER_HOME=/tmp/bench-composer
WORKDIR /app
COPY --from=app-source /app/ /app/
RUN --mount=type=cache,target=/tmp/bench-composer/cache \
    if [ "$APP" = symfony ]; then \
        composer install --no-interaction --no-dev --prefer-dist --no-scripts --optimize-autoloader; \
    else \
        composer install --no-interaction --no-dev --prefer-dist --no-plugins --no-scripts --optimize-autoloader; \
    fi && mkdir -p var/cache var/logs storage/framework/views
FROM ${FPM} AS fpm
COPY docker/fpm.conf /usr/local/etc/php-fpm.d/zzz-bench.conf
CMD ["php-fpm", "-F"]
FROM ${FRANKEN} AS worker
COPY docker/worker.Caddyfile /bench-config/Caddyfile
CMD ["frankenphp", "run", "--config", "/bench-config/Caddyfile", "--adapter", "caddyfile"]
FROM ${ENGINE} AS bench
WORKDIR /app
COPY --chown=www-data:www-data --from=installed /app/ /app/
COPY --from=fixture /bench/ /bench/
COPY docker/bench.ini /usr/local/etc/php/conf.d/zz-bench.ini
ENV XDG_CONFIG_HOME=/tmp/bench-config XDG_DATA_HOME=/tmp/bench-data
USER www-data
