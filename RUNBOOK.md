# Viral Shorts_rcm: how to make one Short
Channel: Viral Shorts_rcm (@Viral_Shorts_rcm). English, viewers mostly in the United States. 30 to 45 seconds, 1080x1920, 30 fps.

## Steps
1. `./setup.sh` (needs npm and pip). 
2. **Read the results.** Get the last 28 days per video from the YouTube connector. Read `ledger.json`. Never repeat a story. Prefer the family with the best median views, but change the setting, structure, colours and music every time: near-identical videos are bad for viewers and break YouTube's inauthentic content rules.
3. **Check the facts** in at least two reliable sources. Write only what they support. Disputed detail: say so or leave it out. Not allowed: retracted studies, private individuals by name, politics, medical advice, tragedies as jokes, anything sexual or cruel.
4. **Script**: `./new_video.sh <name>`, then write `videos/<name>/script.json` = [[id, text, pause],...]. 85 to 115 words. First line = the strangest true fact, no greeting. One idea per line. Numbers in words. End with a twist that makes the first line worth hearing again.
5. `python3 tts/gen.py videos/<name>`; `python3 tts/align.py videos/<name>`; `python3 make_data.py videos/<name>`. If align prints "oov" or ERR, respell or time that line by hand in words.json.
6. **Film**: rewrite `videos/<name>/film.js` for the new story (the copy is the beaver film, a working example; `examples/car_wash/film.js` is another). Every picture is drawn in code with `rig.js`: S() painted shape, person(), limb(), hand(), CAST (Milo, Dot, Rosa, Gus, Hank); `base.js`: plate, bub, conf, spark, cam, shake, STUD. Scenes are `[start, end, (g,t)=>{}]`; time them with `w(lineId, word, n)`. New picture every 2 to 4 seconds, showing what the voice says. The first frame must already show the strange thing. Captions sit at y=1500: keep faces and text away from there, and keep the bottom 380 px and right 120 px free of anything important. Colours need six digits (#ffffff).
   Never draw an existing character, brand logo or a real person's likeness. Never quote lyrics or copied text.
7. **Sound**: in `audio/mix.py` rewrite only the SCORE and EFFECTS blocks between the markers. Original music only. The printed voice-minus-rest must be 6 dB or more on every line; final about -14 LUFS, peak about -1.5.
8. **Captions**: in `caps.py`, under MERGES, turn spoken numbers into figures.
9. **Look**: `node host.mjs still 0,30,60,... st/a_` and `python3 sheet.py s.jpg 6 320 st/a_*.jpg`, then look at the sheet. Fix cropped words, covered faces, broken drawings.
10. `./build.sh "$PWD/videos/<name>" Name.mp4`. 

## Must pass before it goes on YouTube
- Every number and claim matches a source. Title and description promise only what is shown.
- check.py: right frame count, no dark frames, frozen frames 6 or fewer.
- The final overview (ov.jpg) was looked at, and nothing is cropped, blank or unreadable.
- Sound numbers above are met. Nobody can listen here: say so in the report.
If a check still fails after two repairs: do NOT publish. Send the file and say what failed.

## Upload
- `./share_video.sh <file> <clone>` prints a public link. It overwrites the branch temp-video-upload only.
- youtube_upload_video: privacy private, publish_at = the slot, made_for_kids false, category 22, tags, title under 70 characters, description = 2 or 3 true sentences + 3 to 5 hashtags.
- Read the video back and confirm title, length and privacy. Then run `./clear_share.sh <clone>`.
- Free Windsor trial: 1 upload per day (reset at midnight Pacific). If the limit or a payment blocks the upload, do not work around it: send the file with its title and description.
- Add the video to ledger.json and push to the branch shorts-kit only.
