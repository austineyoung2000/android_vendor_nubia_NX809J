# NX809J only: build the exact native SM8850 display group tested on A16 donor.
# The hybrid OTA preserves all other runtime vendor files.
PRODUCT_PACKAGES += \
    libsdmcore \
    libsdmclient \
    libsdmdal \
    libsdmutils \
    libdrmutils \
    libsdedrm \
    libgpu_tonemapper \
    vendor.qti.hardware.display.composer-service
