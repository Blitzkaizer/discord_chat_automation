import os
import json
from typing import List, Dict
from moviepy import ImageSequenceClip, VideoFileClip, concatenate_videoclips, AudioFileClip, CompositeAudioClip

try:
    from src.assets import AssetManager
except ImportError:
    from assets import AssetManager

class VideoEditor:
    def __init__(self, config_path: str = None):
        if config_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            self.config_path = os.path.join(base_dir, "config.json")
        else:
            self.config_path = config_path

        self.fps = 30
        self.load_config()
        self.assets = AssetManager()

    def load_config(self):
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    config = json.load(f)
                    video_cfg = config.get("video", {})
                    self.fps = video_cfg.get("fps", 30)
            except Exception as e:
                print(f"Error loading config.json: {e}")

    # Compatibility Helpers for MoviePy v1.x and v2.x
    def subclip_compatible(self, clip, start, end):
        if hasattr(clip, "subclipped"):
            return clip.subclipped(start, end)
        return clip.subclip(start, end)

    def set_start_compatible(self, clip, t):
        if hasattr(clip, "with_start"):
            return clip.with_start(t)
        return clip.set_start(t)

    def scale_volume_compatible(self, clip, factor):
        if hasattr(clip, "with_volume_scaled"):
            return clip.with_volume_scaled(factor)
        if hasattr(clip, "volumex"):
            return clip.volumex(factor)
        try:
            from moviepy.audio.fx.volumex import volumex
            return clip.fx(volumex, factor)
        except Exception:
            return clip

    def set_audio_compatible(self, clip, audio):
        if hasattr(clip, "with_audio"):
            return clip.with_audio(audio)
        return clip.set_audio(audio)

    def set_duration_compatible(self, clip, duration):
        if hasattr(clip, "with_duration"):
            return clip.with_duration(duration)
        return clip.set_duration(duration)

    def resize_compatible(self, clip, width, height):
        if hasattr(clip, "resized"):
            try:
                return clip.resized(new_size=(width, height))
            except TypeError:
                return clip.resized(newsize=(width, height))
        if hasattr(clip, "resize"):
            try:
                return clip.resize(newsize=(width, height))
            except TypeError:
                return clip.resize(new_size=(width, height))
        return clip


    def compile_video(self, frame_paths: List[str], script: Dict, output_path: str, insertions: List[tuple] = None) -> str:
        """
        Compiles the list of frame images into an MP4 video,
        generating and mixing the sound effects timeline dynamically.
        Optionally splices in meme video clips at trigger frame indices.
        """
        print(f"Compiling final video using MoviePy (FPS: {self.fps})...")
        if not insertions:
            insertions = []

        # 1. Determine video dimensions (based on the first frame image)
        from PIL import Image
        first_img = Image.open(frame_paths[0])
        video_w, video_h = first_img.size
        print(f"Detected frame dimensions: {video_w}x{video_h}")

        # 2. Build the video segments list
        video_clips = []
        insertions_with_durations = [] # stores (trigger_time_original, clip_duration)
        
        # Sort insertions by frame index
        sorted_insertions = sorted(insertions, key=lambda x: x[0])
        
        current_frame = 0
        running_time_offset = 0.0
        
        # We also need to extract audios from meme clips to add them to composite audio
        meme_audio_clips = []
        
        for trigger_frame, clip_name in sorted_insertions:
            if trigger_frame >= len(frame_paths):
                continue
                
            # A. Compile the image sequence before this trigger
            if trigger_frame > current_frame:
                segment_frames = frame_paths[current_frame:trigger_frame]
                seg_clip = ImageSequenceClip(segment_frames, fps=self.fps)
                video_clips.append(seg_clip)
                
            # B. Load the meme video clip
            meme_clip_path = os.path.join(self.assets.memes_dir, f"{clip_name}.mp4")
            if os.path.exists(meme_clip_path):
                try:
                    meme_clip = VideoFileClip(meme_clip_path)
                    # Resize to fit the output resolution
                    meme_clip = self.resize_compatible(meme_clip, video_w, video_h)
                    
                    # Original time when this trigger occurs
                    trigger_time_orig = trigger_frame / self.fps
                    
                    # Store duration
                    clip_dur = meme_clip.duration
                    insertions_with_durations.append((trigger_time_orig, clip_dur))
                    
                    # Extract and position meme audio at shifted start time
                    if meme_clip.audio:
                        meme_audio = meme_clip.audio
                        # Shift time = trigger_time_orig + current accumulated offset
                        shifted_start = trigger_time_orig + running_time_offset
                        meme_audio = self.set_start_compatible(meme_audio, shifted_start)
                        meme_audio_clips.append(meme_audio)
                        
                    video_clips.append(meme_clip)
                    running_time_offset += clip_dur
                except Exception as e:
                    print(f"Warning: Failed to load meme clip {clip_name}: {e}")
            else:
                print(f"Warning: Meme clip file not found at {meme_clip_path}")
                
            current_frame = trigger_frame
            
        # C. Compile the remaining image sequence
        if current_frame < len(frame_paths):
            segment_frames = frame_paths[current_frame:]
            seg_clip = ImageSequenceClip(segment_frames, fps=self.fps)
            video_clips.append(seg_clip)
            
        # D. Combine all video clips
        if len(video_clips) == 1:
            video_clip = video_clips[0]
        else:
            video_clip = concatenate_videoclips(video_clips, method="compose")
            
        total_duration = video_clip.duration
        print(f"Stitched video duration: {total_duration:.2f}s")
        
        # 3. Helper to shift any timestamp past insertions
        def get_shifted_time(t):
            shifted = t
            for trigger_t_orig, dur in insertions_with_durations:
                if t >= trigger_t_orig:
                    shifted += dur
            return shifted

        # 4. Build the audio track list
        audio_clips = []
        
        # Paths to standard SFX files
        ping_path = os.path.join(self.assets.sfx_dir, "discord_ping.mp3")
        join_path = os.path.join(self.assets.sfx_dir, "discord_join.mp3")
        leave_path = os.path.join(self.assets.sfx_dir, "discord_leave.mp3")
        typing_path = os.path.join(self.assets.sfx_dir, "keyboard_typing.ogg")
        
        # Meme SFX paths (support .wav and .mp3)
        sfx_paths = {
            "vine_boom": os.path.join(self.assets.sfx_dir, "vine_boom.mp3"),
            "error_buzz": os.path.join(self.assets.sfx_dir, "error_buzz.mp3"),
            "metal_pipe": os.path.join(self.assets.sfx_dir, "metal_pipe.mp3"),
            "nudge": os.path.join(self.assets.sfx_dir, "nudge.wav"),
            "usb_connect": os.path.join(self.assets.sfx_dir, "usb_connect.wav"),
            "usb_disconnect": os.path.join(self.assets.sfx_dir, "usb_disconnect.wav"),
            "discord_join": join_path,
            "discord_leave": leave_path,
            "discord_ping": ping_path
        }

        # Calculate exact script timeline for sound triggers
        messages = script["messages"]
        current_t = 0.0
        
        # Load keyboard click base clip once
        click_base_clip = None
        if os.path.exists(typing_path):
            try:
                click_base_clip = AudioFileClip(typing_path)
            except Exception as e:
                print(f"Warning: Failed to load base click clip: {e}")
                
        import random
        
        for msg in messages:
            sender = msg["sender"]
            typing_dur = float(msg.get("typing_duration", 1.0))
            delay = float(msg.get("delay_after", 1.0))
            sfx_tag = msg.get("sfx", None)
            
            if sender == "System":
                typing_dur = 0.0
                
            start_typing = current_t
            end_typing = current_t + typing_dur
            message_visible_until = end_typing + delay
            
            # A. Add typing click loop audio during typing duration (using continuous typing clip)
            if typing_dur > 0.1 and click_base_clip:
                try:
                    shifted_start = get_shifted_time(start_typing)
                    # Use a random offset in the typing track to bypass the silent intro and ensure variety
                    max_start = max(0.0, click_base_clip.duration - typing_dur - 1.0)
                    start_offset = random.uniform(2.0, min(70.0, max_start)) if max_start > 2.0 else 0.0
                    
                    typing_clip = self.subclip_compatible(click_base_clip, start_offset, start_offset + typing_dur)
                    typing_clip = self.scale_volume_compatible(typing_clip, 6.0) # Boosted to compensate for quiet recording
                    typing_clip = self.set_start_compatible(typing_clip, shifted_start)
                    audio_clips.append(typing_clip)
                except Exception as e:
                    print(f"Warning: Failed to load continuous typing audio: {e}")
            
            # B. Add notification ping / meme sound effect when message appears
            sfx_to_play = None
            if sfx_tag:
                sfx_to_play = sfx_paths.get(sfx_tag, None)
            elif sender != "System":
                # Default message appearance ping
                sfx_to_play = ping_path
                
            if sfx_to_play and os.path.exists(sfx_to_play):
                try:
                    sfx_clip = AudioFileClip(sfx_to_play)
                    # Set sfx volume
                    vol = 0.75 if sfx_tag in ["vine_boom", "metal_pipe", "nudge"] else 0.5
                    sfx_clip = self.scale_volume_compatible(sfx_clip, vol)
                    
                    # Shift start time
                    shifted_end = get_shifted_time(end_typing)
                    sfx_clip = self.set_start_compatible(sfx_clip, shifted_end)
                    audio_clips.append(sfx_clip)
                except Exception as e:
                    print(f"Warning: Failed to load SFX audio {sfx_to_play}: {e}")
                    
            current_t = message_visible_until

        # Add the meme audio clips that we extracted from video inserts
        audio_clips.extend(meme_audio_clips)

        # 5. Composite all audio tracks together
        if audio_clips:
            try:
                composite_audio = CompositeAudioClip(audio_clips)
                video_clip = self.set_audio_compatible(video_clip, composite_audio)
                print("Audio tracks successfully composited and attached.")
            except Exception as e:
                print(f"Warning: Failed to composite audio clips: {e}. Video will be silent.")
        
        # 6. Write final MP4 video file
        temp_audio_file = os.path.join(self.assets.temp_dir, "temp-audio.m4a")
        if os.path.exists(temp_audio_file):
            try:
                os.unlink(temp_audio_file)
            except Exception:
                pass
                
        print(f"Writing final video file: {output_path}...")
        video_clip.write_videofile(
            output_path,
            fps=self.fps,
            codec="libx264",
            audio_codec="aac",
            temp_audiofile=temp_audio_file,
            remove_temp=True,
            threads=4,
            preset="ultrafast"
        )
        
        # Clean up moviepy cache
        video_clip.close()
        print("Video editing complete!")
        return output_path

if __name__ == "__main__":
    print("Testing VideoEditor...")
    editor = VideoEditor()
