# PolyTV
IPTV client powered by [iptv-org](https://github.com/iptv-org/iptv). Streams from thousands of free public channels organized by country.





## Requirements
Before installing, make sure FFmpeg is available on your system. PySide6 uses it as the multimedia backend.

**Linux (Debian/Ubuntu)**
```bash
sudo apt install ffmpeg
```

**Linux (Fedora)**
```bash
sudo dnf install ffmpeg
```

**Linux (Arch)**
```bash
sudo pacman -S ffmpeg
```

**macOS**
```bash
brew install ffmpeg
```

**Windows**
Download from https://ffmpeg.org/download.html and add the `bin` folder to your `PATH`.





## Install
```bash
pip3 install --upgrade git+https://github.com/pusheandoando/polytv.git
```





## Run
```bash
polytv
# or
python3 -m polytv
```