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

**Della's own voice** (chapters VIII and X to XIII, recorded again): close to the storyteller's and not the same. On sample lines the median pitch is 205 Hz against 202 Hz. The recogniser heard 1,069 words in five chapters with 13 differences (1.2 %), all read; they are names or spellings of the same sound ("gym" for "Jim", "a while"), and "enfolded" heard as "unfolded" as before. Word onsets: 95 % within 127 ms of the median. An earlier, brighter blend was dropped because the owner found it shrill; it also added a stray "s" at the edges of phrases, which `synth.py` guards against. Whether she sounds natural is for a human ear.

## The words on the page

`lettering.cjs` sets each of the 128 text blocks on six screens (three phones from 360×640, three wide) and checks that none leaves the screen or touches the controls: all clear. `sweep.cjs` runs the direction at 1,847 moments on a wide and an upright screen: no errors, no missing pictures or sounds.

## The player

Scripts are in `tools/verify`. All ran in headless Chromium with software graphics.

**Promises the player makes**: `behave.cjs`, 21 checks, all pass, no page errors. They cover: silence before the first touch; pause and resume; next and previous sentence and scene; seeking within and across scenes; a seek rebuilding exactly the picture and lit words that ordinary playing would have reached; changing edition without losing the place; 1.5× speed measured at 1.50× with pitch preserved; the bookmark after a reload; the object theatre opening and returning; the glossary; double-click to hear a sentence; the one setting, the pace of the voice; the ending.

**Coming in**: `entering.cjs`, seven cases, all pass. Opening the book fills the screen from the reader's own tap, then locks a phone upright. Tried as a phone (open, only listen, only read), a WeChat-like browser that refuses the lock, an iPhone-like one without full screen, one that refuses everything, and a desktop. The story plays in every case and goes on after leaving full screen. These are imitations in Chromium; real phones were not used for this check.

**Coming back**: `returning.cjs`, all pass. If the page is reloaded under the reader within half an hour (the hosted page was updated, or the phone dropped it), it opens on the same moment with one button to go on, in the same edition, instead of on the cover. Later than that the cover offers the place. Every scene was also run across its last second into the next one, up to the end of the story.

**Controls**: `returning.cjs` b and c also check that the controls stay away when one chapter runs into the next, and that they leave by themselves after a touch.

**Safari's engine**: run once in WebKitGTK 2.52 with an iPhone WeChat user agent, an upright window and sound allowed only after a tap: it opens and speaks, also when the recording takes three seconds to arrive; each chapter runs into the next; a reload comes back to its place. Without a tap it stays silent, so the rule was really in force. This is the engine, not an iPhone: the ringer switch, locking the screen, calls, and WeChat on an iPhone have not been tried. The owner reports that WeChat on an Android phone plays well.

**Bad days**: `hardship.cjs`, eight cases, all kept playing with the words lit.

| Case | Time from "Open the book" to speech |
|---|---|
| No pictures arrive | 0.5 s |
| No narration arrives | 3.1 s, then the text goes on in silence, at reading time |
| No music or effects | 1.4 s |
| Every file fails once | 1.4 s |
| 1.6 Mbit/s, 300 ms latency | 3.0 s |
| No WebGL (canvas renderer) | 0.3 s |
| Reduced motion | 1.4 s |
| Graphics context lost and restored | 1.6 s |

Three cases ran side by side on a machine without a graphics card, so these times are on the slow side.

**The last two rounds of looking**: the story was photographed every six seconds at 390 by 844 (160 frames a round) and read through, with selected moments at 1280 by 720. After the second round: every picture and sound found at 1,883 moments in each of two shapes, captions clear at six screen sizes; opening, playing, seeking, chapter changes and the ending pass. The ten paintings of batches four and five were then looked at in place, upright and wide, and the light and framing set for them; no moment uses a stand-in picture any more. The mix has not been judged by ear in these rounds, and no real iPhone has been tried.
