import os
import json
import math
import random
from typing import List, Dict, Tuple
from PIL import Image, ImageDraw, ImageFont

try:
    from src.assets import AssetManager
except ImportError:
    from assets import AssetManager

class DiscordRenderer:
    def __init__(self, config_path: str = None):
        if config_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            self.config_path = os.path.join(base_dir, "config.json")
        else:
            self.config_path = config_path

        self.width = 1920
        self.height = 1080
        self.fps = 30
        self.bg_color = (49, 51, 56, 255)       # Discord #313338
        self.header_color = (43, 45, 49, 255)   # Discord #2b2d31
        self.border_color = (31, 32, 35, 255)   # Discord #1f2023
        self.input_color = (56, 58, 64, 255)    # Discord #383a40
        self.text_white = (219, 222, 225, 255)  # Discord #dbdee1
        self.text_gray = (148, 155, 164, 255)   # Discord #949ba4
        self.text_muted = (109, 111, 120, 255)  # Discord #6d6f78
        self.typing_speed_wpm = 200

        self.load_config()
        self.assets = AssetManager()
        self.avatar_cache = {}

    def load_config(self):
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    config = json.load(f)
                    video_cfg = config.get("video", {})
                    res = video_cfg.get("resolution", [1920, 1080])
                    self.width, self.height = res[0], res[1]
                    self.fps = video_cfg.get("fps", 30)
                    self.typing_speed_wpm = video_cfg.get("typing_speed_wpm", 200)
            except Exception as e:
                print(f"Error loading config.json: {e}")

    def wrap_text(self, text: str, font: ImageFont.FreeTypeFont, max_width: int) -> List[str]:
        """Wraps text to fit a maximum width using font metrics."""
        words = text.split(" ")
        lines = []
        current_line = []
        for word in words:
            test_line = " ".join(current_line + [word])
            bbox = font.getbbox(test_line)
            w = bbox[2] - bbox[0]
            if w <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(" ".join(current_line))
                    current_line = [word]
                else:
                    lines.append(word)
                    current_line = []
        if current_line:
            lines.append(" ".join(current_line))
        return lines

    def get_role_color(self, role: str) -> Tuple[int, int, int, int]:
        """Returns the username color based on the character role."""
        r = role.lower()
        if "mod" in r or "admin" in r:
            return (52, 152, 219, 255)   # Blurple/Blue
        elif "hack" in r:
            return (46, 204, 113, 255)   # Green
        elif "girl" in r:
            return (233, 30, 99, 255)    # Fuchsia/Pink
        elif "politician" in r:
            return (230, 126, 34, 255)   # Orange/Gold
        else:
            return (242, 243, 245, 255)  # White/Light Gray

    def make_rounded_avatar(self, avatar_path: str, size: int) -> Image.Image:
        """Loads and crops an avatar into a circular image with caching."""
        cache_key = (avatar_path, size)
        if cache_key in self.avatar_cache:
            return self.avatar_cache[cache_key]

        try:
            avatar = Image.open(avatar_path).convert("RGBA")
        except Exception:
            avatar = Image.new("RGBA", (size, size), (114, 137, 218, 255))
            
        avatar = avatar.resize((size, size), Image.Resampling.LANCZOS)
        mask = Image.new("L", (size, size), 0)
        draw = ImageDraw.Draw(mask)
        draw.ellipse((0, 0, size, size), fill=255)
        
        result = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        result.paste(avatar, (0, 0), mask=mask)
        
        self.avatar_cache[cache_key] = result
        return result

    def render_discord_ui(self, draw: ImageDraw.ImageDraw, channel_name: str, is_vertical: bool, is_typing: bool, typist_name: str, frame_idx: int) -> Tuple[int, int, int, int]:
        header_h = 140 if is_vertical else 110
        footer_h = 180 if is_vertical else 150
        input_margin = 25 if is_vertical else 50
        input_h = 80 if is_vertical else 70
        
        # Centered card dimensions (zoomed in for better readability)
        win_w = 1040 if is_vertical else 1500
        win_h = 1200 if is_vertical else 850
        
        x_min = (self.width - win_w) // 2
        x_max = x_min + win_w
        y_min_win = (self.height - win_h) // 2
        y_max_win = y_min_win + win_h
        
        # Draw the gray chat container card
        draw.rectangle([x_min, y_min_win, x_max, y_max_win], fill=self.bg_color)
        
        # Draw the header inside the card
        draw.rectangle([x_min, y_min_win, x_max, y_min_win + header_h], fill=self.header_color)
        draw.line([x_min, y_min_win + header_h - 1, x_max, y_min_win + header_h - 1], fill=self.border_color, width=1)
        
        try:
            bold_font = ImageFont.truetype(self.assets.bold_font, 42 if is_vertical else 34)
            regular_font = ImageFont.truetype(self.assets.regular_font, 30 if is_vertical else 24)
        except Exception:
            bold_font = regular_font = ImageFont.load_default()
            
        hx = x_min + 35
        header_text_y = y_min_win + (header_h - (42 if is_vertical else 34)) // 2
        
        # Draw clean and generic header title without the #channel-name
        if is_vertical:
            draw.text((hx, header_text_y), "Group Chat", fill=(255, 255, 255, 255), font=bold_font)
        else:
            desc_text = "Welcome to general discussion! Let's stay friendly."
            draw.text((hx, header_text_y), desc_text, fill=self.text_gray, font=regular_font)

        # Draw the footer inside the card
        input_x1 = x_min + input_margin
        input_x2 = x_max - input_margin
        input_y1 = y_max_win - footer_h + (footer_h - input_h) // 2
        input_y2 = input_y1 + input_h
        
        draw.rounded_rectangle([input_x1, input_y1, input_x2, input_y2], radius=10, fill=self.input_color)
        
        placeholder = "Type a message..."
        try:
            placeholder_font = ImageFont.truetype(self.assets.regular_font, 28 if is_vertical else 22)
        except Exception:
            placeholder_font = ImageFont.load_default()
            
        p_bbox = placeholder_font.getbbox(placeholder)
        p_h = p_bbox[3] - p_bbox[1]
        draw.text((input_x1 + 30, input_y1 + (input_h - p_h) // 2), placeholder, fill=self.text_muted, font=placeholder_font)

        typing_y = input_y1 - (45 if is_vertical else 35)
        if is_typing and typist_name:
            typing_text = f"{typist_name} is typing"
            try:
                typing_font = ImageFont.truetype(self.assets.regular_font, 24 if is_vertical else 18)
            except Exception:
                typing_font = ImageFont.load_default()
                
            draw.text((input_x1 + 10, typing_y), typing_text, fill=self.text_gray, font=typing_font)
            
            text_w = typing_font.getbbox(typing_text)[2] - typing_font.getbbox(typing_text)[0]
            dot_base_x = input_x1 + 10 + text_w + 12
            dot_base_y = typing_y + (typing_font.getbbox(typing_text)[3] - typing_font.getbbox(typing_text)[1]) // 2 + 6
            
            for dot_idx in range(3):
                delay = dot_idx * 0.4
                offset_y = math.sin(frame_idx * 0.25 - delay) * 5
                dot_x = dot_base_x + dot_idx * 12
                draw.ellipse((dot_x - 3, dot_base_y + offset_y - 3, dot_x + 3, dot_base_y + offset_y + 3), fill=self.text_gray)

        return (x_min, y_min_win + header_h, x_max, typing_y - 5)

    def render_closeup_message(self, canvas: Image.Image, msg: Dict, is_vertical: bool, characters: List[Dict]):
        draw = ImageDraw.Draw(canvas)
        
        # Background fill (Discord dark gray)
        canvas.paste(self.bg_color, [0, 0, self.width, self.height])
        
        sender = msg["sender"]
        text = msg["text"]
        
        # Setup fonts
        try:
            name_font = ImageFont.truetype(self.assets.bold_font, 48 if is_vertical else 42)
            msg_font = ImageFont.truetype(self.assets.regular_font, 40 if is_vertical else 36)
            time_font = ImageFont.truetype(self.assets.regular_font, 32 if is_vertical else 28)
        except Exception:
            name_font = msg_font = time_font = ImageFont.load_default()
            
        avatar_size = 120 if is_vertical else 100
        gap = 25
        
        char_map = {c["name"]: c for c in characters}
        char_info = char_map.get(sender, {"role": "User"})
        role = char_info.get("role", "User")
        
        if sender == "System":
            max_w = self.width - 200
            lines = self.wrap_text(text, msg_font, max_w)
            line_h = 50 if is_vertical else 44
            total_h = len(lines) * line_h
            
            y = (self.height - total_h) // 2
            text_color = (237, 66, 69, 255) if "ban" in text.lower() or "kick" in text.lower() else self.text_gray
            for line in lines:
                line_w = msg_font.getbbox(line)[2] - msg_font.getbbox(line)[0]
                x = (self.width - line_w) // 2
                draw.text((x, y), f"[System] {line}", fill=text_color, font=msg_font)
                y += line_h
            return

        max_text_w = self.width - (avatar_size + gap + 200)
        lines = self.wrap_text(text, msg_font, max_text_w)
        line_h = 52 if is_vertical else 46
        text_h = len(lines) * line_h
        
        name_bbox = name_font.getbbox(sender)
        name_w = name_bbox[2] - name_bbox[0]
        name_h = name_bbox[3] - name_bbox[1]
        
        header_h = max(name_h, 35)
        content_h = header_h + 15 + text_h
        total_h = max(avatar_size, content_h)
        
        # Calculate maximum line width to center the block accurately
        max_line_w = name_w + 150
        for line in lines:
            lw = msg_font.getbbox(line)[2] - msg_font.getbbox(line)[0]
            if lw > max_line_w:
                max_line_w = lw
                
        total_w = avatar_size + gap + min(max_text_w, max_line_w)
        
        start_x = (self.width - total_w) // 2
        start_y = (self.height - total_h) // 2
        
        # 1. Draw Avatar
        avatar_path = self.assets.generate_letter_avatar(sender)
        avatar_round = self.make_rounded_avatar(avatar_path, avatar_size)
        canvas.paste(avatar_round, (start_x, start_y), mask=avatar_round)
        
        # 2. Draw Name
        name_x = start_x + avatar_size + gap
        name_y = start_y
        name_color = self.get_role_color(role)
        draw.text((name_x, name_y), sender, fill=name_color, font=name_font)
        
        # 3. Draw Time
        time_x = name_x + name_w + 20
        time_y = name_y + (name_h - (time_font.getbbox("Today")[3] - time_font.getbbox("Today")[1])) // 2 + 5
        draw.text((time_x, time_y), "Today at 5:02 PM", fill=self.text_gray, font=time_font)
        
        # 4. Draw Message text
        text_y = name_y + header_h + 15
        for line in lines:
            if "@" in line:
                words = line.split(" ")
                wx = name_x
                for w in words:
                    if w.startswith("@"):
                        m_bbox = msg_font.getbbox(w)
                        m_w = m_bbox[2] - m_bbox[0]
                        draw.rounded_rectangle(
                            [wx - 3, text_y - 2, wx + m_w + 6, text_y + line_h - 4], 
                            radius=6, 
                            fill=(88, 101, 242, 60), 
                            outline=(88, 101, 242, 255),
                            width=1
                        )
                        draw.text((wx, text_y), w, fill=(114, 137, 218, 255), font=msg_font)
                        wx += m_w + 15
                    else:
                        w_w = msg_font.getbbox(w)[2] - msg_font.getbbox(w)[0]
                        draw.text((wx, text_y), w, fill=self.text_white, font=msg_font)
                        wx += w_w + 12
            else:
                draw.text((name_x, text_y), line, fill=self.text_white, font=msg_font)
            text_y += line_h

    def draw_message_viewport(self, canvas: Image.Image, active_msgs: List[Dict], scroll_y: float, chat_bounds: Tuple[int, int, int, int], is_vertical: bool, characters: List[Dict]) -> float:
        draw = ImageDraw.Draw(canvas)
        x_min, y_min, x_max, y_max = chat_bounds
        
        try:
            name_font = ImageFont.truetype(self.assets.bold_font, 34 if is_vertical else 30)
            msg_font = ImageFont.truetype(self.assets.regular_font, 30 if is_vertical else 26)
            time_font = ImageFont.truetype(self.assets.regular_font, 24 if is_vertical else 20)
        except Exception:
            name_font = msg_font = time_font = ImageFont.load_default()

        viewport_w = x_max - x_min
        viewport_h = y_max - y_min
        
        msg_y = 20
        msg_positions = []
        
        avatar_size = 80 if is_vertical else 70
        left_margin = 35 if is_vertical else 50
        text_x = left_margin + avatar_size + 20
        max_text_w = viewport_w - text_x - left_margin
        
        char_map = {c["name"]: c for c in characters}
        
        # 1. Group consecutive messages from the same sender (or System)
        if not active_msgs:
            recent_active_msgs = []
        else:
            active_sender = "System"
            for msg in reversed(active_msgs):
                if msg["sender"] != "System":
                    active_sender = msg["sender"]
                    break
            
            collected = []
            for msg in reversed(active_msgs):
                if msg["sender"] == active_sender or msg["sender"] == "System":
                    collected.append(msg)
                else:
                    break
            recent_active_msgs = list(reversed(collected))[-6:]

        # 2. Compute heights and check compact status
        for idx, msg in enumerate(recent_active_msgs):
            sender = msg["sender"]
            text = msg["text"]
            
            if sender == "System":
                lines = self.wrap_text(text, msg_font, viewport_w - left_margin * 2)
                line_h = 36 if is_vertical else 32
                height = len(lines) * line_h + 20
                msg_positions.append((msg, msg_y, height, sender, False))
                msg_y += height
                continue

            is_compact = (idx > 0 and recent_active_msgs[idx - 1]["sender"] == sender)
            lines = self.wrap_text(text, msg_font, max_text_w)
            line_h = 42 if is_vertical else 38
            text_h = len(lines) * line_h
            
            if is_compact:
                height = text_h + 12
            else:
                height = max(avatar_size, 40 + text_h) + 20
                
            msg_positions.append((msg, msg_y, height, sender, is_compact))
            msg_y += height

        total_content_height = msg_y + 20
        
        target_scroll = 0.0
        if total_content_height > viewport_h:
            target_scroll = float(total_content_height - viewport_h)
            
        draw_h = int(max(viewport_h, total_content_height))
        temp_img = Image.new("RGBA", (viewport_w, draw_h), (0, 0, 0, 0))
        temp_draw = ImageDraw.Draw(temp_img)
        
        # 3. Bottom alignment shift
        offset_y = 0
        if total_content_height < viewport_h:
            offset_y = int(viewport_h - total_content_height)
            
        # 4. Render messages onto temp_img
        for msg, y, height, sender, is_compact in msg_positions:
            text = msg["text"]
            
            if sender == "System":
                lines = self.wrap_text(text, msg_font, viewport_w - left_margin * 2)
                sys_y = y + offset_y + 8
                line_h = 36 if is_vertical else 32
                for line in lines:
                    text_color = (237, 66, 69, 255) if "ban" in text.lower() or "kick" in text.lower() else self.text_gray
                    temp_draw.text((left_margin, sys_y), f"[System] {line}", fill=text_color, font=msg_font)
                    sys_y += line_h
                continue
                
            lines = self.wrap_text(text, msg_font, max_text_w)
            line_h = 42 if is_vertical else 38
            
            if not is_compact:
                char_info = char_map.get(sender, {"role": "User"})
                role = char_info.get("role", "User")
                
                avatar_path = self.assets.generate_letter_avatar(sender)
                avatar_round = self.make_rounded_avatar(avatar_path, avatar_size)
                temp_img.paste(avatar_round, (left_margin, y + offset_y + 8), mask=avatar_round)
                
                name_color = self.get_role_color(role)
                temp_draw.text((text_x, y + offset_y + 8), sender, fill=name_color, font=name_font)
                
                name_w = name_font.getbbox(sender)[2] - name_font.getbbox(sender)[0]
                time_x = text_x + name_w + 15
                temp_draw.text((time_x, y + offset_y + 16 if is_vertical else y + offset_y + 14), "Today at 5:02 PM", fill=self.text_gray, font=time_font)
                
                ty = y + offset_y + 48 if is_vertical else y + offset_y + 44
            else:
                ty = y + offset_y + 6
                
            for line in lines:
                if "@" in line:
                    words = line.split(" ")
                    wx = text_x
                    for w in words:
                        if w.startswith("@"):
                            m_bbox = msg_font.getbbox(w)
                            m_w = m_bbox[2] - m_bbox[0]
                            temp_draw.rounded_rectangle(
                                [wx - 3, ty - 2, wx + m_w + 6, ty + line_h - 4], 
                                radius=4, 
                                fill=(88, 101, 242, 60), 
                                outline=(88, 101, 242, 255),
                                width=1
                            )
                            temp_draw.text((wx, ty), w, fill=(114, 137, 218, 255), font=msg_font)
                            wx += m_w + 12
                        else:
                            w_w = msg_font.getbbox(w)[2] - msg_font.getbbox(w)[0]
                            temp_draw.text((wx, ty), w, fill=self.text_white, font=msg_font)
                            wx += w_w + 10
                else:
                    temp_draw.text((text_x, ty), line, fill=self.text_white, font=msg_font)
                    
                ty += line_h
                
        crop_y1 = int(scroll_y)
        crop_y2 = crop_y1 + viewport_h
        
        if crop_y2 > draw_h:
            crop_y1 = draw_h - viewport_h
            crop_y2 = draw_h
            if crop_y1 < 0:
                crop_y1 = 0
                crop_y2 = draw_h
                
        cropped_view = temp_img.crop((0, crop_y1, viewport_w, crop_y2))
        canvas.paste(cropped_view, (x_min, y_min), mask=cropped_view)
        
        return target_scroll

    def render_video_frames(self, script: Dict, output_dir: str = None) -> Tuple[List[str], List[tuple]]:
        if output_dir is None:
            output_dir = self.assets.temp_dir
            
        print(f"Starting frame-by-frame render for: '{script.get('title')}'")
        self.assets.clean_temp()

        messages = script["messages"]
        characters = script["characters"]
        channel_name = script.get("channel", "general")
        
        is_vertical = self.height > self.width
        
        timeline = []
        current_t = 0.0
        insertions = []
        
        for msg in messages:
            sender = msg["sender"]
            typing_dur = float(msg.get("typing_duration", 1.0))
            delay = float(msg.get("delay_after", 1.0))
            
            if sender == "System":
                typing_dur = 0.0
                
            start_typing = current_t
            end_typing = current_t + typing_dur
            message_visible_until = end_typing + delay
            
            timeline.append({
                "msg": msg,
                "start_typing": start_typing,
                "end_typing": end_typing,
                "visible_until": message_visible_until,
                "sfx": msg.get("sfx", None),
                "meme_clip": msg.get("meme_clip", None)
            })
            
            current_t = message_visible_until
            
        total_duration = current_t
        total_frames = int(total_duration * self.fps)
        print(f"Total video duration: {total_duration:.2f}s ({total_frames} frames @ {self.fps}fps)")

        scroll_y = 0.0
        target_scroll_y = 0.0
        
        # Snap Zoom effect tracking
        zoom_frames_left = 0
        zoom_factor = 1.0
        shake_intensity = 0
        
        frame_paths = []
        
        for f_idx in range(total_frames):
            t = f_idx / self.fps
            
            active_msgs = []
            is_typing = False
            typist_name = ""
            active_sfx = None
            
            for item in timeline:
                msg = item["msg"]
                if t >= item["end_typing"]:
                    active_msgs.append(msg)
                    
                if item["start_typing"] <= t < item["end_typing"]:
                    is_typing = True
                    typist_name = msg["sender"]
                    
                frame_trigger = int(item["end_typing"] * self.fps)
                if f_idx == frame_trigger:
                    if item["sfx"]:
                        active_sfx = item["sfx"]
                        print(f"Frame {f_idx}: Triggering sound effect: {active_sfx}")
                    if item["meme_clip"]:
                        insertions.append((f_idx, item["meme_clip"]))
                        print(f"Frame {f_idx}: Registering meme clip insert: {item['meme_clip']}")
                        
            # Trigger snappy zoom on comedic/dramatic sounds
            if active_sfx in ["vine_boom", "metal_pipe", "error_buzz", "nudge"]:
                zoom_frames_left = 10  # Snap zoom for 10 frames
                shake_intensity = 6 if active_sfx in ["vine_boom", "metal_pipe"] else 4
                zoom_factor = 1.15 if active_sfx in ["vine_boom", "metal_pipe"] else 1.08
                
            dx, dy = 0, 0
            if zoom_frames_left > 0 and active_msgs:
                # closeup zoom frame - render centered closeup message
                frame_img = Image.new("RGBA", (self.width, self.height), self.bg_color)
                self.render_closeup_message(frame_img, active_msgs[-1], is_vertical, characters)
                
                current_intensity = int(shake_intensity * (zoom_frames_left / 10.0))
                if current_intensity < 1:
                    current_intensity = 1
                dx = random.randint(-current_intensity, current_intensity)
                # For vertical videos, add small vertical shake; horizontal only for landscape
                dy = random.randint(-current_intensity // 2, current_intensity // 2) if is_vertical else 0
                
                zoom_frames_left -= 1
            else:
                # normal frame - use black background to frame the centered card
                frame_img = Image.new("RGBA", (self.width, self.height), (0, 0, 0, 255))
                draw = ImageDraw.Draw(frame_img)
                
                chat_bounds = self.render_discord_ui(draw, channel_name, is_vertical, is_typing, typist_name, f_idx)
                target_scroll_y = self.draw_message_viewport(frame_img, active_msgs, scroll_y, chat_bounds, is_vertical, characters)
                scroll_y = scroll_y * 0.8 + target_scroll_y * 0.2
                
            final_frame = Image.new("RGB", (self.width, self.height), (0, 0, 0)) # Pure black background
            final_frame.paste(frame_img.convert("RGB"), (dx, dy))
            
            frame_path = os.path.join(output_dir, f"frame_{f_idx:05d}.png")
            final_frame.save(frame_path)
            frame_paths.append(frame_path)
            
            if f_idx % 200 == 0:
                print(f"Rendered frame {f_idx}/{total_frames}...")
 
        print(f"Frame rendering complete! Generated {len(frame_paths)} frames inside {output_dir}")
        return frame_paths, insertions

if __name__ == "__main__":
    print("Testing DiscordRenderer...")
    renderer = DiscordRenderer()
    
    test_script = {
        "title": "Unlocking the Channel",
        "channel": "general-chat",
        "characters": [
            {"name": "MemePurr", "role": "User"},
            {"name": "ModSlayer", "role": "Moderator"}
        ],
        "messages": [
            {"sender": "MemePurr", "text": "hey mod, can we unlock general chat? i want to play a game", "typing_duration": 1.5, "delay_after": 0.8},
            {"sender": "ModSlayer", "text": "Fine, let's start the trivia contest. No cheating!", "typing_duration": 1.2, "delay_after": 1.5}
        ]
    }
    
    paths, insertions = renderer.render_video_frames(test_script)
    print(f"Generated {len(paths)} frames.")
