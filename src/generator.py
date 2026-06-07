import os
import json
import random
from typing import Dict, List

# Roster of available imaginary characters
CHARACTERS_ROSTER = [
    {"name": "MemePurr", "role": "User", "desc": "The clever cat protagonist who uses logic traps."},
    {"name": "ModSlayer", "role": "Moderator", "desc": "The power-tripping, rule-obsessed server administrator."},
    {"name": "Nooblet", "role": "User", "desc": "The clueless, naive gamer who makes funny typos."},
    {"name": "HaxorPaws", "role": "Hacker", "desc": "The smug hacker cat who trolls moderators."},
    {"name": "NekoChic", "role": "E-Girl", "desc": "A sweet-talking e-girl who gets admin easily."},
    {"name": "GamerDono", "role": "VIP / Server Booster", "desc": "A wealthy server booster whom ModSlayer brown-noses."},
    {"name": "WhiskerCop", "role": "Admin / Server Owner", "desc": "The strict super-admin who intervenes to ban power-tripping mods."},
    {"name": "ChefClaws", "role": "User", "desc": "A chef who only talks about recipes but gets flagged for typing words like 'knife' or 'chopping'."}
]

# Longer fallback script (approx 3 minutes) when Gemini is offline
OFFLINE_LONG_SCRIPT = {
    "title": "The Absurd Trivia Showdown",
    "channel": "general-chat",
    "characters": [
        {"name": "MemePurr", "role": "User"},
        {"name": "ModSlayer", "role": "Moderator"},
        {"name": "Nooblet", "role": "User"},
        {"name": "GamerDono", "role": "VIP / Server Booster"},
        {"name": "NekoChic", "role": "E-Girl"},
        {"name": "HaxorPaws", "role": "Hacker"},
        {"name": "ChefClaws", "role": "User"},
        {"name": "WhiskerCop", "role": "Admin / Server Owner"}
    ],
    "messages": [
        {"sender": "WhiskerCop", "text": "Welcome to the Server Trivia Contest! Winner gets the VIP role.", "typing_duration": 1.5, "delay_after": 1.0, "sfx": "discord_ping"},
        {"sender": "Nooblet", "text": "yay! i love trival! i am smart", "typing_duration": 0.5, "delay_after": 0.8},
        {"sender": "MemePurr", "text": "Good luck everyone. Try not to fail, Nooblet.", "typing_duration": 1.0, "delay_after": 0.5},
        {"sender": "WhiskerCop", "text": "Question 1: What is the largest planet in our solar system?", "typing_duration": 1.2, "delay_after": 1.2},
        {"sender": "GamerDono", "text": "Jupiter. Easy.", "typing_duration": 0.6, "delay_after": 0.8},
        {"sender": "MemePurr", "text": "Jupiter.", "typing_duration": 0.4, "delay_after": 0.5},
        {"sender": "Nooblet", "text": "the sun", "typing_duration": 0.5, "delay_after": 0.9, "sfx": "error_buzz"},
        {"sender": "ModSlayer", "text": "Nooblet... the sun is a star, not a planet.", "typing_duration": 1.5, "delay_after": 1.0},
        {"sender": "Nooblet", "text": "but it is big and round? and yellow?", "typing_duration": 0.8, "delay_after": 0.8},
        {"sender": "NekoChic", "text": "i think the largest planet is GamerDono's wallet because he boosts the server 💎", "typing_duration": 1.8, "delay_after": 1.2, "sfx": "discord_join"},
        {"sender": "GamerDono", "text": "Haha, thanks NekoChic.", "typing_duration": 0.8, "delay_after": 1.0},
        {"sender": "ModSlayer", "text": "Correct answer: Jupiter. Points go to GamerDono.", "typing_duration": 1.4, "delay_after": 1.0},
        {"sender": "WhiskerCop", "text": "Question 2: How many seconds are in a single year?", "typing_duration": 1.2, "delay_after": 1.5},
        {"sender": "ChefClaws", "text": "Wait, it depends if we are cooking a 3-minute egg or a slow roast.", "typing_duration": 1.6, "delay_after": 1.0},
        {"sender": "MemePurr", "text": "Chef, he said in a year, not in a recipe...", "typing_duration": 1.0, "delay_after": 0.8},
        {"sender": "Nooblet", "text": "twelve", "typing_duration": 0.4, "delay_after": 0.6},
        {"sender": "ModSlayer", "text": "Twelve?? Nooblet, how do you get twelve?", "typing_duration": 1.2, "delay_after": 1.0},
        {"sender": "Nooblet", "text": "January 2nd, February 2nd, March 2nd... there are 12 seconds!", "typing_duration": 1.6, "delay_after": 1.2, "sfx": "vine_boom"},
        {"sender": "MemePurr", "text": "Wow. That is... technically correct, but mathematically ridiculous.", "typing_duration": 1.5, "delay_after": 1.2},
        {"sender": "WhiskerCop", "text": "I will actually accept that for comedic genius. 1 point to Nooblet.", "typing_duration": 1.8, "delay_after": 1.5, "sfx": "discord_ping"},
        {"sender": "Nooblet", "text": "OMG I AM GENIUS", "typing_duration": 0.6, "delay_after": 0.8},
        {"sender": "ModSlayer", "text": "This is a violation of official trivia rules!", "typing_duration": 1.5, "delay_after": 1.0, "sfx": "error_buzz"},
        {"sender": "WhiskerCop", "text": "My server, my rules, ModSlayer. Question 3: Tell me a story one word at a time. Start with 'Once'.", "typing_duration": 1.8, "delay_after": 1.2},
        {"sender": "MemePurr", "text": "Once", "typing_duration": 0.4, "delay_after": 0.6},
        {"sender": "GamerDono", "text": "upon", "typing_duration": 0.4, "delay_after": 0.5},
        {"sender": "NekoChic", "text": "a", "typing_duration": 0.3, "delay_after": 0.4},
        {"sender": "Nooblet", "text": "banana", "typing_duration": 0.4, "delay_after": 0.8, "sfx": "metal_pipe"},
        {"sender": "ModSlayer", "text": "Nooblet! It's supposed to be 'Once upon a time'!", "typing_duration": 1.5, "delay_after": 1.0},
        {"sender": "Nooblet", "text": "but banana is tastier than time", "typing_duration": 0.8, "delay_after": 0.8},
        {"sender": "ChefClaws", "text": "Agreed. Bananas are great in cake.", "typing_duration": 1.0, "delay_after": 0.6},
        {"sender": "HaxorPaws", "text": "let's rewrite the story: Once upon a banana, there was a hacker.", "typing_duration": 1.8, "delay_after": 1.0, "sfx": "usb_connect"},
        {"sender": "ModSlayer", "text": "HaxorPaws, stop editing the text stream!", "typing_duration": 1.4, "delay_after": 0.8},
        {"sender": "HaxorPaws", "text": "initiating story override... the hacker ate the banana.", "typing_duration": 1.5, "delay_after": 1.0, "sfx": "nudge"},
        {"sender": "Nooblet", "text": "NOOO MY BANANA!", "typing_duration": 0.6, "delay_after": 0.8},
        {"sender": "WhiskerCop", "text": "Ok, this story is chaotic. Let's do the tie-breaker debate.", "typing_duration": 1.6, "delay_after": 1.2},
        {"sender": "WhiskerCop", "text": "Could a billion lions beat the sun?", "typing_duration": 1.4, "delay_after": 1.5},
        {"sender": "GamerDono", "text": "No. The sun is literally a giant ball of nuclear fire. The lions would vaporize.", "typing_duration": 2.0, "delay_after": 1.2},
        {"sender": "MemePurr", "text": "But what if they attack at night?", "typing_duration": 1.0, "delay_after": 1.5, "sfx": "vine_boom"},
        {"sender": "ModSlayer", "text": "Wait... what?", "typing_duration": 0.8, "delay_after": 1.0},
        {"sender": "Nooblet", "text": "YES! at night the sun is sleeping! lions win!", "typing_duration": 1.2, "delay_after": 1.0, "sfx": "discord_ping"},
        {"sender": "ChefClaws", "text": "Also, lions could form a shield if they are stacked nicely.", "typing_duration": 1.5, "delay_after": 1.2},
        {"sender": "ModSlayer", "text": "ARE YOU ALL INSANE? The sun doesn't sleep at night! The Earth just rotates!", "typing_duration": 2.2, "delay_after": 1.2, "sfx": "error_buzz"},
        {"sender": "HaxorPaws", "text": "shhh, don't ruin the lions' strategy, ModSlayer.", "typing_duration": 1.4, "delay_after": 0.8},
        {"sender": "WhiskerCop", "text": "MemePurr's tactical logic of attacking at night wins it. 1 point to MemePurr!", "typing_duration": 1.8, "delay_after": 1.5, "sfx": "metal_pipe"},
        {"sender": "MemePurr", "text": "Thank you, sir. I have solved astrophysics.", "typing_duration": 1.2, "delay_after": 1.0},
        {"sender": "System", "text": "MemePurr has been granted the VIP role.", "typing_duration": 0.0, "delay_after": 1.5, "sfx": "discord_ping"},
        {"sender": "Nooblet", "text": "GG. i am going to sleep now. night sun!", "typing_duration": 0.8, "delay_after": 1.0},
        {"sender": "GamerDono", "text": "GG. Fun game.", "typing_duration": 0.6, "delay_after": 0.8},
        {"sender": "WhiskerCop", "text": "GG everyone. Thanks for playing!", "typing_duration": 1.2, "delay_after": 1.5}
    ]
}

# Standard short offline scripts (Must be self-contained with a funny punchline)
OFFLINE_SHORT_SCRIPTS = [
    {
        "title": "Spelling Test Autocorrect Fail",
        "channel": "spelling-bee",
        "characters": [
            {"name": "ModSlayer", "role": "Moderator"},
            {"name": "Nooblet", "role": "User"}
        ],
        "messages": [
            {"sender": "ModSlayer", "text": "Welcome to the server spelling test. First word: HELLO.", "typing_duration": 2.0, "delay_after": 1.0},
            {"sender": "Nooblet", "text": "hell", "typing_duration": 0.5, "delay_after": 0.8},
            {"sender": "ModSlayer", "text": "Excuse me? Language! This is a Christian server!", "typing_duration": 1.8, "delay_after": 1.0, "sfx": "discord_ping"},
            {"sender": "Nooblet", "text": "WAIT", "typing_duration": 0.4, "delay_after": 0.5},
            {"sender": "Nooblet", "text": "i meant hello, keyboard autocorrected me!", "typing_duration": 1.2, "delay_after": 1.2},
            {"sender": "ModSlayer", "text": "Hmm. Suspicious. Next word: BANANA.", "typing_duration": 1.5, "delay_after": 1.0},
            {"sender": "Nooblet", "text": "ban u", "typing_duration": 0.6, "delay_after": 0.8},
            {"sender": "ModSlayer", "text": "WHAT DID YOU SAY? ARE YOU THREATENING ME?", "typing_duration": 2.0, "delay_after": 1.0, "sfx": "error_buzz"},
            {"sender": "Nooblet", "text": "NO! BANANA!", "typing_duration": 0.8, "delay_after": 0.5},
            {"sender": "Nooblet", "text": "my spacebar is broken", "typing_duration": 1.0, "delay_after": 1.0},
            {"sender": "ModSlayer", "text": "That's it. BANNED.", "typing_duration": 1.0, "delay_after": 0.8, "sfx": "vine_boom"},
            {"sender": "System", "text": "Nooblet has been banned.", "typing_duration": 0.0, "delay_after": 2.0, "sfx": "discord_leave"}
        ]
    }
]

class DialogueGenerator:
    def __init__(self, config_path: str = None):
        if config_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            self.config_path = os.path.join(base_dir, "config.json")
        else:
            self.config_path = config_path

        self.api_key = ""
        self.model_name = "gemini-1.5-flash"
        self.load_config()

    def load_config(self):
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    config = json.load(f)
                    gemini_cfg = config.get("gemini", {})
                    self.api_key = gemini_cfg.get("api_key", "") or os.environ.get("GEMINI_API_KEY", "")
                    self.model_name = gemini_cfg.get("model", "gemini-1.5-flash")
            except Exception as e:
                print(f"Error loading config.json: {e}")

    def generate_script(self, topic: str = None, make_long: bool = True) -> Dict:
        """Generates a script using Gemini or falls back to an offline template."""
        if not self.api_key:
            print("No Gemini API key found. Selecting pre-defined script...")
            if make_long:
                return OFFLINE_LONG_SCRIPT
            else:
                return random.choice(OFFLINE_SHORT_SCRIPTS)

        length_desc = "long, detailed (70-90 messages total, running around 3 minutes)" if make_long else "short, punchy (10-15 messages total, running 30-40 seconds)"
        print(f"Connecting to Gemini API to generate a {length_desc} dialogue...")
        
        try:
            import google.generativeai as genai
            genai.configure(api_key=self.api_key)
            model = genai.GenerativeModel(self.model_name)
            
            roster_str = json.dumps(CHARACTERS_ROSTER, indent=2)
            
            prompt = f"""
            You are a master comedy writer specializing in creating viral, high-retention Discord simulation skits.
            
            Task: Write a funny, fast-paced Discord conversation transcript based on the following topic/genre: '{topic or "Random internet humor"}'.
            
            IMPORTANT: If the topic is "Random internet humor", you MUST pick a completely random, highly creative setup from a wide list of premises (such as a gaming session, a trivia contest, a word game, a debate on an absurd topic like 'could a billion lions beat the sun?', a funny roleplay fail, tech support satire, or a word-by-word storytelling game) to ensure that every single script generated is completely unique, fresh, and different from previous scripts. 
            Do NOT write about moderators power-tripping, rule enforcement, or banning people. Focus on funny social interactions, group dynamics, game play, and clever text-based comedy.
            
            Creative Guidelines:
            - Draw inspiration from world-class stand-up comedians: focus on observational comedy, sharp setups, punchline delivery, and highly relatable daily life struggles or internet culture.
            
            Video Length Request: The conversation must be {length_desc}.
            
            IMPORTANT pacing rules:
            - Typing durations and delays must vary dynamically (e.g., rapid-fire typing of 0.4s for short reactions to dramatic pauses of 2.2s for long announcements). Uniform pacing is forbidden.
            - If make_long is False (for YouTube Shorts), the script MUST be a completely self-contained funny story with a clear beginning, middle, and a strong punchline ending. Do NOT let it end abruptly.
            
            Character Roster & Personality Guide:
            You MUST ONLY use characters from this roster:
            {roster_str}
            - Do NOT use trademarked names. Use MemePurr, Nooblet, HaxorPaws, NekoChic, ModSlayer, GamerDono, WhiskerCop, ChefClaws.
            - Note: ModSlayer doesn't have to be a power-tripping moderator; he can just be a regular participant who is overly serious, rule-abiding, or competitive.
            
            Comedic Premise Ideas (Select one randomly or mix them):
            1. Gaming Sessions: The characters are playing a multiplayer game (e.g. Minecraft, trivia, or a word-association game) where Nooblet keeps misunderstanding the rules or ChefClaws keeps posting cooking terms instead of game commands.
            2. Absurd Debates: An intense, passionate argument breaks out over something completely trivial (e.g., whether a hotdog is a sandwich, how to wear pants if you were a dog, or a bizarre conspiracy theory).
            3. Word Games / Counting: The server tries to play a counting game or a one-word-at-a-time story game, but one character keeps accidentally or intentionally messing up the sequence in hilarious ways.
            4. Trivia / Quiz Contest: WhiskerCop hosts a quiz show with a prize, but the contestants (MemePurr, GamerDono, etc.) give increasingly ridiculous, funny answers.
            5. Sound Effect (SFX) Pacing: Timed sound effects at exact punchlines. Use:
               - 'vine_boom' or 'metal_pipe' for major shock moments / logic trap reveals.
               - 'error_buzz' when commands fail or a user gets demoted/warned.
               - 'nudge' or 'usb_connect'/'usb_disconnect' when computer glitches occur.
               - 'discord_join' / 'discord_leave' for users arriving or leaving.
            
            Format: You MUST return ONLY a raw JSON object with the following exact structure, no markdown fences (like ```json), no explanations, no text before or after the JSON:
            {{
              "title": "Short descriptive video title",
              "channel": "general-chat",
              "characters": [
                {{"name": "MemePurr", "role": "User"}},
                {{"name": "ModSlayer", "role": "Moderator"}},
                {{"name": "Nooblet", "role": "User"}}
              ],
              "messages": [
                {{
                  "sender": "MemePurr",
                  "text": "hello guys",
                  "typing_duration": 0.6,
                  "delay_after": 1.2,
                  "sfx": "discord_ping"
                }},
                {{
                  "sender": "System",
                  "text": "ModSlayer has joined the server.",
                  "typing_duration": 0.0,
                  "delay_after": 1.5,
                  "sfx": "discord_join"
                }}
              ]
            }}
            
            Let's generate the JSON:
            """
            
            response = model.generate_content(prompt)
            clean_text = response.text.strip()
            
            if clean_text.startswith("```"):
                lines = clean_text.split("\n")
                clean_text = "\n".join(lines[1:-1]) if lines[-1].startswith("```") else "\n".join(lines[1:])
            clean_text = clean_text.strip("`").strip()
            if clean_text.startswith("json"):
                clean_text = clean_text[4:].strip()
                
            script_data = json.loads(clean_text)
            print(f"Gemini successfully generated: '{script_data.get('title')}'")
            return script_data
            
        except Exception as e:
            print(f"Warning: Failed to generate script via Gemini API: {e}. Falling back to offline scripts.")
            return OFFLINE_LONG_SCRIPT if make_long else random.choice(OFFLINE_SHORT_SCRIPTS)
            
        except Exception as e:
            print(f"Warning: Failed to generate script via Gemini API: {e}. Falling back to offline scripts.")
            return OFFLINE_LONG_SCRIPT if make_long else random.choice(OFFLINE_SHORT_SCRIPTS)

if __name__ == "__main__":
    print("Testing DialogueGenerator...")
    gen = DialogueGenerator()
    script = gen.generate_script("a hacker tries to hack a moderator", make_long=True)
    print(json.dumps(script, indent=2))
