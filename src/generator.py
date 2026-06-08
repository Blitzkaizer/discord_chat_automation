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
    {"name": "ChefClaws", "role": "User", "desc": "A chef who only talks about recipes but gets flagged for typing words like 'knife' or 'chopping'."},
    {"name": "Trump", "role": "Politician", "desc": "Boastful, interrupts others, claims everything he does is 'huge' or 'the best in history', calls opponents 'losers'."},
    {"name": "Obama", "role": "Politician", "desc": "Smooth, articulate, pauses frequently, uses formal/eloquent phrasing, tries to mediate disputes."},
    {"name": "Biden", "role": "Politician", "desc": "Forgetful, talks about chocolate chip ice cream or trains, trails off, says 'Look, jack!' or 'No malarkey!'"},
    {"name": "Putin", "role": "Politician", "desc": "Cold, menacing, speaks in brief, direct sentences, hints at hacking the server or power grid."},
    {"name": "Modi", "role": "Politician", "desc": "Dramatic, patriotic, addresses everyone as 'Mitron' (friends), talks about tea, yoga, and progress."}
]

# Trivia showdown offline long script
OFFLINE_LONG_SCRIPT_TRIVIA = {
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

# Presidents Minecraft server offline long script
OFFLINE_LONG_SCRIPT_PRESIDENTS = {
    "title": "Presidents Minecraft Server Dispute",
    "channel": "general",
    "characters": [
        {"name": "Trump", "role": "Politician"},
        {"name": "Obama", "role": "Politician"},
        {"name": "Biden", "role": "Politician"},
        {"name": "Putin", "role": "Politician"},
        {"name": "Modi", "role": "Politician"}
    ],
    "messages": [
        {"sender": "Trump", "text": "Who griefed my beautiful diamond mansion? It was huge. The greatest mansion ever built.", "typing_duration": 1.5, "delay_after": 1.2},
        {"sender": "Obama", "text": "Now, Donald... let me be clear. I was busy constructing a redstone sorting system. It wasn't me.", "typing_duration": 2.2, "delay_after": 1.0},
        {"sender": "Biden", "text": "Wait, what game is this? Is this the one with the blocks? I think my dog ate my keyboard.", "typing_duration": 1.8, "delay_after": 1.2},
        {"sender": "Trump", "text": "Joe, you don't even know how to open the inventory. Complete disaster. A total loser.", "typing_duration": 1.2, "delay_after": 0.8},
        {"sender": "Modi", "text": "Mitron! Let us not fight. Let us build a beautiful community farm. Farming is the future.", "typing_duration": 1.6, "delay_after": 1.0},
        {"sender": "Putin", "text": "I see your mansion, Donald. It has no roof. Very vulnerable.", "typing_duration": 1.2, "delay_after": 1.5, "sfx": "nudge"},
        {"sender": "Trump", "text": "It has no roof because I was building the tallest tower! The Trump Tower of spawn!", "typing_duration": 1.5, "delay_after": 1.0},
        {"sender": "Obama", "text": "But Donald, a tower without a foundation... well, it's just a stack of dirt blocks.", "typing_duration": 2.0, "delay_after": 1.0},
        {"sender": "Biden", "text": "I like the dirt blocks. They taste like chocolate chip ice cream.", "typing_duration": 1.2, "delay_after": 1.4, "sfx": "vine_boom"},
        {"sender": "Trump", "text": "Look at him. He's eating the blocks. Unbelievable.", "typing_duration": 1.0, "delay_after": 0.8},
        {"sender": "Putin", "text": "Someone left a chest of netherite near spawn. I took it.", "typing_duration": 1.4, "delay_after": 1.2, "sfx": "metal_pipe"},
        {"sender": "Trump", "text": "THAT WAS MY NETHERITE! I mined it in the greatest nether raid in server history!", "typing_duration": 1.6, "delay_after": 0.8},
        {"sender": "Putin", "text": "It is in my vault now. You can try to find it.", "typing_duration": 1.0, "delay_after": 1.5},
        {"sender": "Modi", "text": "Vlad, stealing is not good karma. Come, let us do yoga together to calm your mind.", "typing_duration": 1.8, "delay_after": 1.0},
        {"sender": "Biden", "text": "Is the yoga the one with the mats? My back hurts. Anyway, where are my pants?", "typing_duration": 1.6, "delay_after": 1.2},
        {"sender": "Obama", "text": "Joe, your character isn't wearing armor. That's why you look like you're missing pants.", "typing_duration": 1.8, "delay_after": 1.0},
        {"sender": "Trump", "text": "I have the best armor. Full gold. Looks beautiful, shiny, very expensive.", "typing_duration": 1.4, "delay_after": 0.8},
        {"sender": "Obama", "text": "Donald, gold armor has the lowest durability. It's practically useless against creepers.", "typing_duration": 1.8, "delay_after": 1.2},
        {"sender": "Trump", "text": "Fake news! Gold is power. Obama wants to tax my gold. Not gonna happen.", "typing_duration": 1.5, "delay_after": 0.8},
        {"sender": "Putin", "text": "Creeper is behind you, Donald.", "typing_duration": 0.8, "delay_after": 1.0, "sfx": "error_buzz"},
        {"sender": "System", "text": "Trump was blown up by a Creeper.", "typing_duration": 0.0, "delay_after": 2.0, "sfx": "discord_leave"},
        {"sender": "Trump", "text": "WHO SPAWNED THAT CREEPER? It was a rigged explosion!", "typing_duration": 1.5, "delay_after": 1.0},
        {"sender": "Biden", "text": "Oh look, green fireworks! Happy Fourth of July!", "typing_duration": 1.0, "delay_after": 1.2, "sfx": "vine_boom"},
        {"sender": "Putin", "text": "I have collected your gold armor. Thank you.", "typing_duration": 1.2, "delay_after": 1.2},
        {"sender": "Trump", "text": "Give it back, Vlad! Or I will build an obsidian wall around your base!", "typing_duration": 1.5, "delay_after": 0.8},
        {"sender": "Modi", "text": "Mitron, let us form a coalition. We can build a wall together, but to keep out the monsters.", "typing_duration": 1.8, "delay_after": 1.0},
        {"sender": "Obama", "text": "A bipartisan wall. I can get behind that. But who is going to pay for the obsidian?", "typing_duration": 2.0, "delay_after": 1.2},
        {"sender": "Trump", "text": "We will make the villagers pay for it! I have the best trade deals with the villagers.", "typing_duration": 1.6, "delay_after": 0.8},
        {"sender": "Biden", "text": "The villagers... they have big noses. Like my uncle George. He was a good man.", "typing_duration": 1.8, "delay_after": 1.5},
        {"sender": "Putin", "text": "I have hacked the villagers' AI. They only trade with me now.", "typing_duration": 1.4, "delay_after": 1.2, "sfx": "usb_connect"},
        {"sender": "Trump", "text": "This server is completely compromised! I am calling the admin!", "typing_duration": 1.2, "delay_after": 0.8},
        {"sender": "Obama", "text": "Admin WhiskerCop is offline. We must resolve this diplomatically.", "typing_duration": 1.8, "delay_after": 1.0},
        {"sender": "Modi", "text": "I will pray for peace. And harvest some carrots.", "typing_duration": 1.2, "delay_after": 0.8},
        {"sender": "Biden", "text": "I found a cave. It has glowing blue things. Are they blueberries?", "typing_duration": 1.5, "delay_after": 1.0},
        {"sender": "Obama", "text": "Joe, those are diamonds. Do not mine them with a stone shovel!", "typing_duration": 1.8, "delay_after": 1.0, "sfx": "error_buzz"},
        {"sender": "System", "text": "Biden fell into lava.", "typing_duration": 0.0, "delay_after": 2.0, "sfx": "discord_leave"},
        {"sender": "Biden", "text": "It was very warm. Like a hot tub in Delaware.", "typing_duration": 1.4, "delay_after": 1.2},
        {"sender": "Trump", "text": "Lava! He jumped into lava! Absolute clown show. I would never fall in lava. I am the best swimmer.", "typing_duration": 1.8, "delay_after": 0.8},
        {"sender": "Putin", "text": "I am putting water on the lava. Now it is obsidian. I will mine it.", "typing_duration": 1.5, "delay_after": 1.2},
        {"sender": "Obama", "text": "Excellent teamwork, Vlad. We are making progress.", "typing_duration": 1.5, "delay_after": 1.0},
        {"sender": "Modi", "text": "Let us build a grand temple of peace with this obsidian.", "typing_duration": 1.5, "delay_after": 1.0},
        {"sender": "Trump", "text": "No! We need a portal! A portal to the Nether! I want to fight the Piglins. Tremendous fighters.", "typing_duration": 1.8, "delay_after": 0.8},
        {"sender": "Biden", "text": "I like piglins. They look like bacon. Mmm, bacon.", "typing_duration": 1.2, "delay_after": 1.2, "sfx": "vine_boom"},
        {"sender": "Putin", "text": "I am lighting the portal now.", "typing_duration": 1.0, "delay_after": 1.5, "sfx": "nudge"},
        {"sender": "Trump", "text": "Let's go! Follow me, losers!", "typing_duration": 1.0, "delay_after": 0.8},
        {"sender": "System", "text": "Trump was shot by a Skeleton.", "typing_duration": 0.0, "delay_after": 2.0, "sfx": "discord_leave"},
        {"sender": "Obama", "text": "Well, that was short-lived.", "typing_duration": 1.0, "delay_after": 1.0},
        {"sender": "Modi", "text": "He forgot to wear his shield.", "typing_duration": 1.2, "delay_after": 0.8},
        {"sender": "Putin", "text": "I will take his items again.", "typing_duration": 1.0, "delay_after": 1.0},
        {"sender": "Trump", "text": "Vlad, I see you! Stop looting my corpse! It's illegal!", "typing_duration": 1.4, "delay_after": 0.8},
        {"sender": "Biden", "text": "Where am I? The screen is red. Did I win?", "typing_duration": 1.5, "delay_after": 1.2},
        {"sender": "Obama", "text": "No, Joe. You are at the respawn screen. Just click respawn.", "typing_duration": 1.8, "delay_after": 1.0},
        {"sender": "Biden", "text": "Respawn... is that the button that looks like a waffle?", "typing_duration": 1.4, "delay_after": 1.2, "sfx": "vine_boom"},
        {"sender": "Trump", "text": "Waffle! He thinks it's a waffle! We are led by a man who can't find the respawn button!", "typing_duration": 1.8, "delay_after": 0.8},
        {"sender": "Modi", "text": "Mitron, I have crafted 64 bread. Who wants some food?", "typing_duration": 1.5, "delay_after": 1.0},
        {"sender": "Obama", "text": "I would appreciate some bread, Narendra. Redstone engineering makes me hungry.", "typing_duration": 1.8, "delay_after": 1.0},
        {"sender": "Putin", "text": "I do not need bread. I eat raw salmon.", "typing_duration": 1.2, "delay_after": 1.2},
        {"sender": "Trump", "text": "Salmon? Disgusting. I only eat golden apples. The best food. Very healthy.", "typing_duration": 1.5, "delay_after": 0.8},
        {"sender": "Biden", "text": "I found the waffle button! I am alive! And I have a sword!", "typing_duration": 1.6, "delay_after": 1.0},
        {"sender": "Obama", "text": "Joe, please don't swing that sword near the chests.", "typing_duration": 1.5, "delay_after": 0.8},
        {"sender": "Biden", "text": "Oops. I hit a dog.", "typing_duration": 1.0, "delay_after": 1.2, "sfx": "metal_pipe"},
        {"sender": "Putin", "text": "That was my wolf, Joe.", "typing_duration": 1.0, "delay_after": 1.5, "sfx": "error_buzz"},
        {"sender": "System", "text": "Biden was slain by Wolf.", "typing_duration": 0.0, "delay_after": 2.0, "sfx": "discord_leave"},
        {"sender": "Biden", "text": "He was not a good boy.", "typing_duration": 1.2, "delay_after": 1.2},
        {"sender": "Trump", "text": "Hahaha! Defeated by a dog! Classic Joe!", "typing_duration": 1.4, "delay_after": 0.8},
        {"sender": "Modi", "text": "Peace, everyone. Let us all sit around the campfire and sing.", "typing_duration": 1.6, "delay_after": 1.0},
        {"sender": "Obama", "text": "A campfire session. That sounds reasonable.", "typing_duration": 1.4, "delay_after": 1.0},
        {"sender": "Putin", "text": "I am placing TNT under the campfire.", "typing_duration": 1.5, "delay_after": 1.2, "sfx": "usb_disconnect"},
        {"sender": "Trump", "text": "Wait... is that a pressure plate?", "typing_duration": 1.2, "delay_after": 0.8},
        {"sender": "Obama", "text": "No, Donald, don't step on—", "typing_duration": 1.0, "delay_after": 0.5, "sfx": "error_buzz"},
        {"sender": "System", "text": "Modi, Obama, Trump, and Putin were blown up.", "typing_duration": 0.0, "delay_after": 2.0, "sfx": "discord_leave"},
        {"sender": "Biden", "text": "Wow. More fireworks. This server is so festive.", "typing_duration": 1.5, "delay_after": 1.2, "sfx": "vine_boom"},
        {"sender": "Trump", "text": "VLAD! You blew us all up! That is server treason!", "typing_duration": 1.6, "delay_after": 0.8},
        {"sender": "Putin", "text": "It was a successful operation.", "typing_duration": 1.0, "delay_after": 1.2},
        {"sender": "Obama", "text": "I am banning you from my redstone lab, Vlad.", "typing_duration": 1.5, "delay_after": 1.0},
        {"sender": "Modi", "text": "I must log off now. My tea is ready. Good game, friends.", "typing_duration": 1.6, "delay_after": 1.0, "sfx": "discord_leave"},
        {"sender": "Biden", "text": "Is it ice cream time? I am going to get some chocolate chip.", "typing_duration": 1.5, "delay_after": 1.2, "sfx": "discord_leave"},
        {"sender": "Putin", "text": "I am logging off to plan next heist.", "typing_duration": 1.2, "delay_after": 1.0, "sfx": "discord_leave"},
        {"sender": "Trump", "text": "I am staying to rebuild my massive mansion. It will be even bigger. The biggest.", "typing_duration": 1.8, "delay_after": 1.2},
        {"sender": "Obama", "text": "Good luck, Donald. Don't blow yourself up again.", "typing_duration": 1.5, "delay_after": 1.0, "sfx": "discord_leave"},
        {"sender": "Trump", "text": "GG losers.", "typing_duration": 1.0, "delay_after": 1.5}
    ]
}

OFFLINE_LONG_SCRIPTS = [OFFLINE_LONG_SCRIPT_TRIVIA, OFFLINE_LONG_SCRIPT_PRESIDENTS]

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
                return random.choice(OFFLINE_LONG_SCRIPTS)
            else:
                return random.choice(OFFLINE_SHORT_SCRIPTS)

        length_desc = "long, detailed (at least 80-100 messages total, running around 3 to 4 minutes)" if make_long else "short, punchy (10-15 messages total, running 30-40 seconds)"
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
            
            IMPORTANT length and pacing rules:
            - If make_long is True, you MUST write an extensive transcript of at least 85 messages total (aim for 85-100) to ensure the video lasts 3-4 minutes. Do not summarize, shorten, or end early under any circumstances. Keep the comedic banter going!
            - Typing durations and delays must vary dynamically (e.g., rapid-fire typing of 0.4s for short reactions to dramatic pauses of 2.2s for long announcements). Uniform pacing is forbidden.
            - If make_long is False (for YouTube Shorts), the script MUST be a completely self-contained funny story with a clear beginning, middle, and a strong punchline ending. Do NOT let it end abruptly.
            
            Character Roster & Personality Guide:
            You MUST ONLY use characters from this roster:
            {roster_str}
            - Do NOT use trademarked names outside of this roster. Use MemePurr, Nooblet, HaxorPaws, NekoChic, ModSlayer, GamerDono, WhiskerCop, ChefClaws, Trump, Obama, Biden, Putin, Modi.
            - Note: ModSlayer doesn't have to be a power-tripping moderator; he can just be a regular participant who is overly serious, rule-abiding, or competitive.
            - You can create hilarious political interactions (like Trump arguing with Biden on a Minecraft server, or Obama debating science with MemePurr, or Putin making subtle hacker threats) which make for highly engaging videos.
            
            Comedic Premise Ideas (Select one randomly or mix them):
            1. Gaming Sessions: The characters are playing a multiplayer game (e.g. Minecraft, trivia, or a word-association game) where Nooblet keeps misunderstanding the rules or ChefClaws keeps posting cooking terms instead of game commands. Or the presidents are arguing over resources.
            2. Absurd Debates: An intense, passionate argument breaks out over something completely trivial (e.g., whether a hotdog is a sandwich, how to wear pants if you were a dog, or a bizarre conspiracy theory).
            3. Word Games / Counting: The server tries to play a counting game or a one-word-at-a-time story game, but one character keeps accidentally or intentionally messing up the sequence in hilarious ways.
            4. Trivia / Quiz Contest: WhiskerCop hosts a quiz show with a prize, but the contestants (MemePurr, GamerDono, Trump, Biden, etc.) give increasingly ridiculous, funny answers.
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
            return random.choice(OFFLINE_LONG_SCRIPTS) if make_long else random.choice(OFFLINE_SHORT_SCRIPTS)
            
        except Exception as e:
            print(f"Warning: Failed to generate script via Gemini API: {e}. Falling back to offline scripts.")
            return random.choice(OFFLINE_LONG_SCRIPTS) if make_long else random.choice(OFFLINE_SHORT_SCRIPTS)

if __name__ == "__main__":
    print("Testing DialogueGenerator...")
    gen = DialogueGenerator()
    script = gen.generate_script("a hacker tries to hack a moderator", make_long=True)
    print(json.dumps(script, indent=2))
