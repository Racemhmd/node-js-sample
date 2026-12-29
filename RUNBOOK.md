# Viral Shorts_rcm: how to make one Short
Channel: Viral Shorts_rcm (@Viral_Shorts_rcm). English, viewers mostly in the United States. 30 to 40 seconds, 1080x1920, 30 fps.

## Growth rules (owner's request, 25 December 2026: apply to every new video, from Nullshift on)
They come from the channel's first 5 days: 18 of 29 videos stopped between 800 and 1,380 views, about 44% of views passed the first seconds (22 December), and two videos with enough data held viewers for 39% and 48% of their length. If newer results disagree with a rule, tell the owner and propose a change.
1. **Opening, then the shock.** Every video starts with the channel opening (owner's request, 25 December 2026): `opening/add_opening.sh <finished.mp4> <result.mp4> [style]`, run last on a file that does not have it yet, after build.sh. Styles: channel (default), star_ninja, nullshift, rank_zero; for a new series add a style with its colours and name in THEMES in `opening/opening.js`. It shows the channel logo (`opening/logo.png`) and a pointer clicking like, subscribe and the bell, adds 2.5 s (owner's request, 25 December 2026) and never gets longer. Right behind it, the first image of the story is the most shocking one, already moving, and the first spoken line is 12 words or fewer. No other title card, greeting or "last time" recap. Look at the join before upload.
2. **Length: 30 to 40 seconds, plus the opening.** Cut every line that does not raise a question or answer one. New picture every 2 to 3 seconds, and a new turn in the story about every 8 seconds.
3. **Ending.** Stop on an unanswered question or a reversal, mid-motion. No long end card: the words "Episode 2" stay 1 second at most, over the picture. Never promise a day for the next episode ("tomorrow") unless its date is fixed.
4. **Series.** Each episode makes sense alone, with its own setting, problem and outcome. Never the same situation with the same result twice: YouTube does not pay for templated or repetitive videos. Same faces, voices and colours for the characters in every episode.
5. **Title.** Under 60 characters, the shock first, "(Nullshift Ep. 1)" last. No hashtags in the title: put 3 in the description.
6. **Reason to subscribe.** Description: 2 sentences, one easy question to answer in the comments, and the series name. Give the owner the same question to pin as a comment.
7. **Rhythm.** One Short a day. Never two episodes of a series on the same day.
8. **Focus.** Owner, 29 December 2026: original stories about superpowers, magic wars and mysterious creatures. No true stories. One new episode a day, made and uploaded by the daily task: see `series/beast_war/README.md`.
9. **Long version.** When a series is finished, propose one 6 to 10 minute episode with new scenes and links between the parts, not the Shorts glued together. Watch time in the Shorts feed does not count towards the watch hours YouTube asks for.
10. **Fiction**: category 24, and "An original fictional story" in the description. The source checks below are for true stories only.
Targets: average watched 60% or more, one Short above 5,000 views, 100 subscribers. They are goals, never promises.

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
10. `./build.sh "$PWD/videos/<name>" Name.mp4`, then `opening/add_opening.sh` on the result. Upload the version with the opening.

## Must pass before it goes on YouTube
- Every number and claim matches a source. Title and description promise only what is shown.
- check.py: right frame count, no dark frames, frozen frames 6 or fewer.
- The final overview (ov.jpg) was looked at, and nothing is cropped, blank or unreadable.
- Sound numbers above are met. Nobody can listen here: say so in the report.
If a check still fails after two repairs: do NOT publish. Send the file and say what failed.

## Upload
- `./share_video.sh <file> <clone>` prints a public link. It overwrites the branch temp-video-upload only.
- youtube_upload_video: privacy private, publish_at = the slot, made_for_kids false, category 22 (24 for fiction), tags, title under 60 characters, description = 2 or 3 true sentences + 3 to 5 hashtags.
- Read the video back and confirm title, length and privacy. Then run `./clear_share.sh <clone>`.
- Free Windsor trial: 1 upload per day (reset at midnight Pacific). If the limit or a payment blocks the upload, do not work around it: send the file with its title and description.
- Add the video to ledger.json and push to the branch shorts-kit only.
