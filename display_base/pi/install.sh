#!/bin/bash
# Star Destroyer display base - one-time setup on Raspberry Pi OS (Bookworm or later, Lite is fine).
# Run from this folder:   sudo ./install.sh
# Then reboot:             sudo reboot
set -e

if [ "$(id -u)" -ne 0 ]; then
    echo "Please run with sudo:  sudo ./install.sh"
    exit 1
fi

USER_NAME="${SUDO_USER:-pi}"
APP_DIR="$(cd "$(dirname "$0")" && pwd)"
CONFIG=/boot/firmware/config.txt
[ -f "$CONFIG" ] || CONFIG=/boot/config.txt

echo "== Installing system packages"
apt-get update
apt-get install -y python3-numpy python3-pil python3-gpiozero python3-lgpio python3-spidev \
                   python3-venv python3-dev build-essential sox libsox-fmt-mp3 fonts-dejavu-core alsa-utils

echo "== Enabling SPI (for the Display HAT Mini)"
raspi-config nonint do_spi 0
# The display uses GPIO 9 (SPI MISO) as its D/C pin, so stop the SPI driver claiming it.
grep -q '^dtoverlay=spi0-2cs,no_miso' "$CONFIG" || echo 'dtoverlay=spi0-2cs,no_miso' >> "$CONFIG"

echo "== Setting up the Audio Amp SHIM in $CONFIG"
cp "$CONFIG" "$CONFIG.before-starshow"
grep -q '^dtoverlay=hifiberry-dac' "$CONFIG" || echo 'dtoverlay=hifiberry-dac' >> "$CONFIG"
sed -i 's/^dtparam=audio=on/#dtparam=audio=on/' "$CONFIG"

echo "== Creating the Python environment and installing the display driver"
sudo -u "$USER_NAME" python3 -m venv --system-site-packages "$APP_DIR/.venv"
sudo -u "$USER_NAME" "$APP_DIR/.venv/bin/pip" install --upgrade st7789

echo "== Installing the start-up service"
sed -e "s#@USER@#$USER_NAME#g" -e "s#@APP@#$APP_DIR#g" "$APP_DIR/starshow.service" \
    > /etc/systemd/system/starshow.service
systemctl daemon-reload
systemctl enable starshow.service

echo
echo "Done. Now reboot with:  sudo reboot"
echo "After the reboot, check it is running with:  systemctl status starshow"
