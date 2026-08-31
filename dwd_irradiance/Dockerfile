ARG BUILD_FROM
FROM $BUILD_FROM

# Home Assistant add-on base images are Alpine-based (musl libc), so
# netCDF4 (a dependency of dwd_global_radiation) has to be built from
# source here rather than using a prebuilt manylinux wheel - hence the
# -dev packages and build toolchain below.
RUN apk add --no-cache \
        python3 \
        py3-pip \
        netcdf \
        hdf5 \
    && apk add --no-cache --virtual .build-deps \
        gcc \
        musl-dev \
        python3-dev \
        netcdf-dev \
        hdf5-dev

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --break-system-packages -r requirements.txt \
    && apk del .build-deps

COPY rootfs/app.py .
COPY rootfs/run.sh /
RUN chmod a+x /run.sh

CMD [ "/run.sh" ]
