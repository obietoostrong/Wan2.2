# Handover: Stronger Daily (fitness)

This chat is for the Stronger Daily fitness content only. The story channel, One Last Chapter, stays in a separate chat.

## Where things are
- Repo: obietoostrong/Wan2.2 (public), branch `claude/ecstatic-cray-mvvnr9` (not merged)
- YouTube channel and TikTok page about fitness. Confirm the exact name with me: I have written both "Strong Daily" and "Stronger Daily".
- YouTube skills: `.claude/skills/` (`/yt-script`, `/yt-package`, `/yt-shorts`, `/yt-seo`, `/yt-plan`, `/yt-retention`). `voice.template.md` is not filled in yet.

## Done
- One vertical video, "The Old Man on Bench Three", 26 s (`youtube_saga/gym.py`). Not confirmed as posted.
  - Title: Why he only lifted the bar
  - Caption: He had a reason. #shorts #fitness #motivation
  - Pinned comment: Who are you training for?
- Five vertical thumbnails (`youtube_saga/gym_thumbs.py`)

## To do: render videos 2 to 5
All are fiction, so don't present them as true.

**2. Day One, Again** (title: He started over 11 times)
Marcus had started over eleven times. On the twelfth, he wrote one rule on his mirror: "Just put on the shoes." Some days he only walked to the mailbox. A year later the rule was still there, and the shoes had been replaced twice.

**3. The Treadmill Rivalry** (title: She never knew it was a race)
For three weeks, Dana raced the woman on the next treadmill. She never won. On the last day she finally said, "You're impossible to beat." The woman pulled out an earbud. "We were racing?"

**4. 5:00 A.M.** (title: Motivation didn't show up)
The alarm went off. Motivation did not show up. It hadn't called or left a note. So Jo went to the gym with Habit, who is less exciting but owns a car.

**5. The Last Rep** (title: "You said one more")
"One more," said the coach. "You said that three reps ago." "And you did three reps you didn't think you had." She stared at him. "That's manipulation." "That's one more."

## Style
Silhouette animation drawn in code, sunrise gym window, amber and navy, burned-in captions, AI narrator (Kokoro, voice `bm_george`), synthesized music, 1080x1920. End card: "SHOW UP / one rep at a time".

## How to render
Videos and images are not saved in git, so they need re-rendering in a new session.

    pip install kokoro-onnx soundfile numpy pillow    # ffmpeg required
    # download kokoro-v1.0.onnx and voices-v1.0.bin from
    # https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0
    cd youtube_saga
    python gym.py MODEL_DIR
    python gym_thumbs.py
