import os
import argparse
import datetime
import copy
from src.assets import AssetManager
from src.generator import DialogueGenerator
from src.renderer import DiscordRenderer
from src.editor import VideoEditor
from src.uploader import YouTubeUploader

def print_banner():
    print("=" * 80)
    print("      DISCORD SIMULATION CHAT AUTO-GENERATOR & UPLOADER (MODERN STYLE)")
    print("=" * 80)

def extract_teaser_script(full_script: dict, max_duration: float = 40.0) -> dict:
    """
    Extracts a shortened teaser version of the script for YouTube Shorts.
    Keeps messages until the total duration reaches max_duration seconds.
    """
    teaser = copy.deepcopy(full_script)
    teaser["title"] = f"{full_script.get('title', 'Teaser')} #shorts"
    
    teaser_messages = []
    current_duration = 0.0
    
    for msg in full_script["messages"]:
        sender = msg["sender"]
        typing_dur = float(msg.get("typing_duration", 1.0))
        delay = float(msg.get("delay_after", 1.0))
        
        if sender == "System":
            typing_dur = 0.0
            
        msg_time = typing_dur + delay
        if current_duration + msg_time > max_duration:
            # Cut here to ensure Short is strictly under the duration limit
            break
            
        teaser_messages.append(msg)
        current_duration += msg_time
        
    # If the first message itself is too long, just take it, otherwise set messages
    teaser["messages"] = teaser_messages if len(teaser_messages) > 0 else full_script["messages"][:2]
    return teaser

def main():
    print_banner()
    
    # Parse CLI arguments
    parser = argparse.ArgumentParser(description="Automate funny Discord chat simulation video creation.")
    parser.add_argument("--topic", type=str, default=None, help="Dialogue topic/genre for Gemini generation.")
    parser.add_argument("--dry-run", action="store_true", help="Generate videos but do NOT upload to YouTube.")
    args = parser.parse_args()

    project_root = os.path.dirname(os.path.abspath(__file__))
    main_video_path = os.path.join(project_root, "assets", "main_video.mp4")
    shorts_video_path = os.path.join(project_root, "assets", "shorts_video.mp4")

    # 1. Initialize Asset Manager and prepare resources
    print("\n[Step 1] Preparing folders, fonts, sound effects, and default avatars...")
    am = AssetManager(project_root)
    am.download_default_assets()

    # 2. Dialogue generation (both long and short scripts separately)
    print("\n[Step 2] Drafting funny Discord conversation transcripts...")
    dg = DialogueGenerator()
    
    print("Generating full landscape script...")
    full_script = dg.generate_script(args.topic, make_long=True)  # Set to True for daily 3-minute videos, False for short 30s testing
    title = full_script.get("title", f"Discord Chat - {datetime.date.today()}")
    channel = full_script.get("channel", "general-chat")
    print(f"Full draft complete! Title: '{title}' in channel: #{channel}")
    
    print("\nGenerating vertical Shorts script...")
    shorts_script = dg.generate_script(args.topic, make_long=False)
    shorts_title = shorts_script.get("title", f"Discord Chat Shorts - {datetime.date.today()}")
    print(f"Shorts draft complete! Title: '{shorts_title}'")

    # 3. Compile Main Video (Landscape, 1920x1080)
    print("\n[Step 3] Rendering Full Landscape Video (1920x1080)...")
    renderer = DiscordRenderer()
    renderer.width, renderer.height = 1920, 1080
    
    # Render frames and fetch dynamic insertions
    frame_paths, insertions = renderer.render_video_frames(full_script)
    if frame_paths:
        editor = VideoEditor()
        editor.fps = renderer.fps
        print("Compiling full landscape episode...")
        editor.compile_video(frame_paths, full_script, main_video_path, insertions=insertions)
    else:
        print("Error rendering main landscape frames.")
        return
 
    # 4. Compile Shorts Video (Portrait, 1080x1920)
    print("\n[Step 4] Rendering Vertical Shorts (1080x1920)...")
    renderer_shorts = DiscordRenderer()
    renderer_shorts.width, renderer_shorts.height = 1080, 1920
    
    frame_paths_shorts, insertions_shorts = renderer_shorts.render_video_frames(shorts_script)
    if frame_paths_shorts:
        editor_shorts = VideoEditor()
        editor_shorts.fps = renderer_shorts.fps
        print("Compiling vertical Short...")
        editor_shorts.compile_video(frame_paths_shorts, shorts_script, shorts_video_path, insertions=insertions_shorts)
    else:
        print("Error rendering shorts portrait frames.")
        return

    # 5. YouTube automatic uploads
    if args.dry_run:
        print("\n[Step 5] Dry-run active. Skipping YouTube uploads.")
    else:
        print("\n[Step 5] Initiating YouTube uploads...")
        try:
            uploader = YouTubeUploader()
            
            # A. Upload Main Video
            main_title = f"{title} (Full Episode)"
            if uploader.check_video_exists(main_title):
                print(f"Skipping upload: Video '{main_title}' already exists.")
            else:
                main_desc = (
                    f"A funny Discord chat simulation skit!\n\n"
                    f"Title: {title}\n"
                    f"Genre: Comedy / Satire / Gaming\n\n"
                    f"Subscribe for more daily automated Discord simulation episodes!"
                )
                main_tags = ["discord", "funny", "chat", "meme", "comedy", "satire"]
                uploader.upload_video(
                    video_path=main_video_path,
                    title=main_title,
                    description=main_desc,
                    tags=main_tags
                )
                
            # B. Upload Shorts Video
            shorts_video_title = shorts_script.get("title", "Discord Chat")
            if not shorts_video_title.lower().endswith("#shorts"):
                shorts_video_title = f"{shorts_video_title} #shorts"
                
            if uploader.check_video_exists(shorts_video_title):
                print(f"Skipping upload: Video '{shorts_video_title}' already exists.")
            else:
                shorts_desc = (
                    f"A funny Discord chat simulation short story!\n"
                    f"Watch more funny episodes on our channel.\n\n"
                    f"#shorts #discord #funny #memes"
                )
                shorts_tags = ["discord", "funny", "chat", "meme", "shorts", "youtubeshorts"]
                uploader.upload_video(
                    video_path=shorts_video_path,
                    title=shorts_video_title,
                    description=shorts_desc,
                    tags=shorts_tags
                )
        except Exception as e:
            print(f"YouTube uploads failed: {e}")

    # 6. Cleanup temporary frame files
    print("\n[Step 6] Cleaning up temporary image frames...")
    am.clean_temp()
    print("\nDaily Discord chat automation process complete! [SUCCESS]")

if __name__ == "__main__":
    main()
