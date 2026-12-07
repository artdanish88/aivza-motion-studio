# Copy-paste prompts (Antigravity, Claude Code, any agent)

## 1. Setup check (first time)
```
Read README.md. Check that Python, ffmpeg and the packages are installed, run python sfx/generate.py,
then render examples/hello.html to out/hello.mp4 and tell me if anything failed.
```

## 2. Pick a style
```
Use the style-picker skill. My video is about <TOPIC>. Show me styles/picker.jpg and recommend 2 styles
with one reason each. Wait for my choice.
```

## 3. Build from a voiceover
```
Use the motion-studio skill. Voiceover: assets/voice.mp3. Style: <STYLE>.
Write storyboard.md first (one visual idea per sentence, a new beat every 2-4 seconds), show it to me,
then build scenes/video.html, run quality-check, fix everything, and render a draft.
```

## 4. Copy a style from a reference
```
Look at these 3 screenshots of a video style I like. Create a new style block .st-<name> in
styles/styles.css that matches the colours, fonts, corners, shadows and texture (free Google Fonts only).
Run styles/picker.py so I can compare it with the other styles.
```

## 5. Refine like an editor
```
The title appears too late, the cards feel stiff (use a spring), and the sound on the number is too loud.
Keep everything else. Fix, run quality-check, and render a new draft.
```

## 6. Final render
```
Render the final video: python engine/render.py scenes/video.html out/final.mp4
--voice assets/voice.mp3 --music assets/music.mp3 --music-db -20
```
