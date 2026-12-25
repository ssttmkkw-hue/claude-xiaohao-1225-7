# The Gift of the Magi

*Living Literature, no. 1.* An illustrated, narrated, playable edition of O. Henry's story (1906): one voice, a few quiet paintings, original music and winter street sound, and four small things you may pick up. The complete text is spoken and shown, unaltered.

> **Work in progress.** The narration, text, music, sound and program are complete. Seven of the nineteen paintings are still to be made, and Della's four portraits are being repainted; until they arrive, existing ones stand in.
>
> **画图的人从这里开始：[ART_BRIEF.md](ART_BRIEF.md)**

## Open it

Serve the `app` folder with any static web server and open `index.html`.

```bash
python3 -m http.server 8000 --directory app
```

Or build one file that needs no server at all:

```bash
python3 tools/build_standalone.py
```

## Four editions, one bookmark

- **The living book.** Paintings, voice, music, objects.
- **The audiobook.** The voice, a lit window, and snow.
- **The reading room.** The typeset text with margin notes; tap old words for their meaning; keep the ones you want.
- **The gallery.** Plates and objects. Pages you have not reached stay under tissue.

Made for a phone held upright; wide screens get their own layout. Opening the book fills the screen. iPhones do not let a web page do that: use Share → Add to Home Screen instead.

Changing edition keeps your place. So does closing the page.

| Key | |
|---|---|
| Space or K | play, pause |
| ← → | previous, next sentence |
| Shift ← → | previous, next scene |
| R | say that sentence again |
| T | show or hide the words |
| M / F | mute / full screen |

## Papers

- [Creative direction and scene plan](docs/creative-direction.md)
- [Architecture, and how to replace the narration](docs/architecture.md)
- [The text and its collation](docs/text-collation.md)
- [Assets and licences](docs/assets-and-licences.md)
- [What was tested, and how](docs/verification.md)
- [Known limits, and what could come next](docs/limits-and-next.md)
- [Art brief: the pictures still needed](ART_BRIEF.md)
- [Workshop studies](experiments/index.html) (serve the project folder, not `app`)
