import os
import requests
from PIL import Image, ImageDraw, ImageFont

class AssetManager:
    def __init__(self, base_dir: str = None):
        if base_dir is None:
            self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        else:
            self.base_dir = base_dir

        self.fonts_dir = os.path.join(self.base_dir, "assets", "fonts")
        self.music_dir = os.path.join(self.base_dir, "assets", "music")
        self.sfx_dir = os.path.join(self.base_dir, "assets", "sfx")
        self.avatars_dir = os.path.join(self.base_dir, "assets", "avatars")
        self.temp_dir = os.path.join(self.base_dir, "assets", "temp")
        self.memes_dir = os.path.join(self.base_dir, "assets", "memes")

        # Create folders
        os.makedirs(self.fonts_dir, exist_ok=True)
        os.makedirs(self.music_dir, exist_ok=True)
        os.makedirs(self.sfx_dir, exist_ok=True)
        os.makedirs(self.avatars_dir, exist_ok=True)
        os.makedirs(self.temp_dir, exist_ok=True)
        os.makedirs(self.memes_dir, exist_ok=True)

        self.setup_fonts()

    def setup_fonts(self):
        """Locates system fonts or uses defaults."""
        system_root = os.environ.get("SystemRoot", "C:\\Windows")
        self.regular_font = os.path.join(system_root, "Fonts", "segoeui.ttf")
        self.bold_font = os.path.join(system_root, "Fonts", "segoeuib.ttf")
        
        # Check fallback if Segoe UI isn't found
        if not os.path.exists(self.regular_font):
            self.regular_font = os.path.join(system_root, "Fonts", "arial.ttf")
            self.bold_font = os.path.join(system_root, "Fonts", "arialbd.ttf")

    def download_file(self, url: str, dest_path: str) -> bool:
        """Helper to download a file from a URL with retries."""
        if os.path.exists(dest_path):
            return True
        try:
            print(f"Downloading asset from: {url} -> {dest_path}")
            headers = {
                'User-Agent': 'DiscordChatAutomationBot/1.0 (navin@gmail.com; Python requests video generator)'
            }
            r = requests.get(url, headers=headers, timeout=15)
            r.raise_for_status()
            with open(dest_path, "wb") as f:
                f.write(r.content)
            print("Download successful.")
            return True
        except Exception as e:
            print(f"Warning: Failed to download asset from {url}: {e}")
            return False

    def download_default_assets(self):
        """Downloads standard Discord sounds, copies Windows system sounds, and prepares sample memes."""
        sfx_urls = {
            "discord_ping.mp3": "https://raw.githubusercontent.com/3kh0/soundboard/main/sounds/discord-notification.mp3",
            "discord_join.mp3": "https://raw.githubusercontent.com/lefuturiste/discord-sounds/master/incoming-user.mp3",
            "discord_leave.mp3": "https://raw.githubusercontent.com/lefuturiste/discord-sounds/master/user-leave.mp3",
            "keyboard_click.mp3": "https://raw.githubusercontent.com/Tomin-Joy/Mechvibe/master/sound1.mp3",
            "keyboard_typing.ogg": "https://upload.wikimedia.org/wikipedia/commons/a/a4/Computer_keyboard.ogg",
            "vine_boom.mp3": "https://raw.githubusercontent.com/3kh0/soundboard/main/sounds/vine-boom.mp3",
            "error_buzz.mp3": "https://raw.githubusercontent.com/3kh0/soundboard/main/sounds/WinError.mp3",
            "metal_pipe.mp3": "https://raw.githubusercontent.com/3kh0/soundboard/main/sounds/metalpipe.mp3"
        }

        for filename, url in sfx_urls.items():
            dest = os.path.join(self.sfx_dir, filename)
            self.download_file(url, dest)

        # Copy local Windows system sounds (nudge, usb connect, usb disconnect)
        import shutil
        win_media_dir = "C:\\Windows\\Media"
        sys_sounds = {
            "Windows Message Nudge.wav": "nudge.wav",
            "Windows Hardware Insert.wav": "usb_connect.wav",
            "Windows Hardware Remove.wav": "usb_disconnect.wav"
        }
        for sys_name, dest_name in sys_sounds.items():
            src_path = os.path.join(win_media_dir, sys_name)
            dest_path = os.path.join(self.sfx_dir, dest_name)
            if os.path.exists(src_path) and not os.path.exists(dest_path):
                try:
                    shutil.copy2(src_path, dest_path)
                    print(f"Copied Windows system sound: {sys_name} -> {dest_name}")
                except Exception as e:
                    print(f"Warning: Failed to copy {sys_name}: {e}")

        # Download a sample meme video clip for testing insertions
        sample_meme_url = "https://github.com/rafaelreis-hotmart/Audio-Sample-files/raw/master/sample.mp4"
        self.download_file(sample_meme_url, os.path.join(self.memes_dir, "sample.mp4"))

    def generate_letter_avatar(self, name: str) -> str:
        """Generates a professional circular letter avatar (Discord style)."""
        avatar_filename = f"avatar_{name.lower().replace(' ', '_')}.png"
        dest_path = os.path.join(self.avatars_dir, avatar_filename)
        
        if os.path.exists(dest_path):
            return dest_path

        size = 128
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        # Harmonious pastel colors based on name hash
        colors = [
            (88, 101, 242, 255),  # Blurple
            (87, 242, 135, 255),  # Green
            (254, 231, 92, 255),  # Yellow
            (235, 69, 158, 255),  # Fuchsia
            (237, 66, 69, 255),   # Red
            (14, 165, 233, 255),  # Sky Blue
            (168, 85, 247, 255)   # Purple
        ]
        color_idx = abs(hash(name)) % len(colors)
        bg_color = colors[color_idx]

        # Draw circle background
        draw.ellipse((0, 0, size, size), fill=bg_color)

        # Draw character initial
        initial = name[0].upper() if name else "?"
        try:
            font = ImageFont.truetype(self.bold_font, 72)
        except Exception:
            font = ImageFont.load_default()

        # Center text alignment
        bbox = draw.textbbox((0, 0), initial, font=font)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]
        
        # Center coordinates
        x = (size - text_w) // 2 - bbox[0]
        y = (size - text_h) // 2 - bbox[1]
        
        # Draw initial (use dark text for yellow/green, white for others)
        text_color = (47, 49, 54, 255) if color_idx in [1, 2] else (255, 255, 255, 255)
        draw.text((x, y), initial, fill=text_color, font=font)

        img.save(dest_path)
        return dest_path

    def clean_temp(self):
        """Cleans temporary frames inside the assets/temp directory."""
        for filename in os.listdir(self.temp_dir):
            file_path = os.path.join(self.temp_dir, filename)
            try:
                if os.path.isfile(file_path):
                    os.unlink(file_path)
            except Exception as e:
                print(f"Error cleaning file {file_path}: {e}")

if __name__ == "__main__":
    print("Testing AssetManager...")
    am = AssetManager()
    am.download_default_assets()
    path = am.generate_letter_avatar("MemePurr")
    print(f"Generated avatar path: {path}")
    print("Asset management test complete.")
