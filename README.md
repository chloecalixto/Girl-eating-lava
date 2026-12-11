# GIRL EATING LAVA — Android Edition (v2.0)

A complete touch-controlled survival game built with Python + Kivy.

## Play on Android (build an APK)

The easiest reliable build path is on a Linux computer (Ubuntu recommended), or Ubuntu in WSL2.

1. Install system packages:
   ```bash
   sudo apt update
   sudo apt install -y python3-pip git zip unzip openjdk-17-jdk \
       build-essential autoconf libtool pkg-config zlib1g-dev \
       libncurses5-dev libncursesw5-dev libtinfo6 cmake
   ```
2. Install Buildozer:
   ```bash
   pip install --user buildozer
   ```
   Make sure `~/.local/bin` is on your PATH.
3. Unzip this project, open a terminal in the project folder, then run:
   ```bash
   buildozer android debug
   ```
   The first build downloads Android build tools and may take a while.
4. When it finishes, the APK will be in `bin/`.
5. Copy the APK to your Android phone, open it, and allow installation from that source if Android asks.

## Game controls

- Tap and hold ◀ / ▶ to move left and right.
- Tap and hold ▲ / ▼ to move up and down.
- Collect the glowing orange lava orbs.
- Avoid falling rocks. You have 3 lives.
- Your best score is saved locally on the device.

## Test on a computer first (optional)

Install Kivy, then run:
```bash
pip install kivy
python main.py
```

The project includes the complete game source and a Buildozer configuration.
