# What was tested, and how

Every line below was run on this build. Things that were not tested are listed at the end.

## The words

| Check | Tool | Result |
|---|---|---|
| Narration script equals the 1906 text | `tools/narration/parse.py` | 2,061 words, 43 paragraphs, identical |
| Displayed words equal the script | assertion in `tools/narration/export.py` | pass, every sentence |
| Notes and glossary point at real sentences | `tools/verify/notes_check.cjs` | 15 notes, 73 glossary entries, all resolve |

## The voice

An independent speech recogniser (Parakeet TDT 0.6b, run locally) transcribed all fifteen recordings: `tools/verify/asr_check.py`.

- 2,108 spoken words, 43 differences (2.0 %). All were read. They are number formats ("$1.87" for "one dollar and eighty-seven cents"), names ("sophroni", "dillingaham"), or near-homophones ("gym" for "Jim", "awhile"). Two are worth a human ear: "enfolded" heard as "unfolded", and "chilly" as "chili".
- Word times: 2,040 word onsets compared with the recogniser's. Median offset −57 ms. Deviation from that median: half within 43 ms, 95 % within 124 ms, worst 303 ms. The recogniser's own time steps are 80 ms, so this confirms word-level highlighting without claiming better than about a tenth of a second.

## The player

Scripts are in `tools/verify`. All ran in headless Chromium with software graphics.

**Promises the player makes**: `behave.cjs`, 21 checks, all pass, no page errors. They cover: silence before the first touch; pause and resume; next and previous sentence and scene; seeking within and across scenes; a seek rebuilding exactly the picture and lit words that ordinary playing would have reached; changing edition without losing the place; 1.5× speed measured at 1.505× with pitch preserved; the bookmark after a reload; the object theatre opening and returning; glossary and saved words; double-click to hear a sentence; stopping at a scene's end; the ending.

**Bad days**: `hardship.cjs`, eight cases, all kept playing with the words lit.

| Case | Time from "Open the book" to speech |
|---|---|
| No pictures arrive | 0.4 s |
| No narration arrives | 1.9 s, then the text goes on in silence, at reading time |
| No music or effects | 0.4 s |
| Every file fails once | 0.9 s |
| 1.6 Mbit/s, 300 ms latency | 2.3 s |
| No WebGL (canvas renderer) | 0.3 s |
| Reduced motion | 0.4 s |
| Graphics context lost and restored | 0.4 s |

