# Assets and licences

The original build used local tools. The Della portraits below used hosted image generation.

## Text

| | |
|---|---|
| Story | O. Henry (William Sydney Porter), "The Gift of the Magi", in *The Four Million*, New York, 1906. Public domain. |
| Source used | Project Gutenberg eBook #2776 (*The Four Million*), via its public GITenberg mirror. Licence text removed; story text unchanged. |
| Collated with | Project Gutenberg eBook #7256 (the story alone). See `text-collation.md`. |

## Voice

| | |
|---|---|
| Narration | Synthetic. Kokoro-82M (Apache-2.0), run locally with onnxruntime. Blends of its published voices: narrator `af_heart`+`af_bella`; Della the same two in other proportions, lifted 3 %; Jim `am_michael`+`am_fenrir`; Madame `af_kore`+`bf_emma`; the prayer, Della's voice with `af_nicole`. |
| Pronunciation | misaki (MIT) with a hand-made list for this story. |
| Checked with | NVIDIA Parakeet TDT 0.6b v2 (CC-BY-4.0), int8 conversion, run locally with sherpa-onnx (Apache-2.0). Used for checking only; not shipped. |

## Pictures

| | |
|---|---|
| Paintings | Made for this edition with Stable Diffusion XL base 1.0 (CreativeML Open RAIL++-M licence), run locally on CPU, from written shot descriptions; several from underpaintings and masks drawn for the purpose. Selected, retouched and combined by hand-written scripts in `tools/art`. |
| Della | The window painting (`della-window`), chosen by the owner as her likeness, three unused candidates, and the six pictures of her with long hair were delivered from Codex, generated with OpenAI image generation in Codex under the applicable OpenAI service terms. The PNGs are preserved in `art-requests/reference/`. |
| Enlarging | Real-ESRGAN `realesr-general-x4v3` (BSD-3-Clause), blended with an ordinary enlargement. |
| Depth maps | Depth Anything V2 Small (Apache-2.0). |
| Watch | The shut case, the open case with a blank dial and the inside of the cover were delivered from Codex, generated with OpenAI image generation in Codex under the applicable OpenAI service terms; the PNGs are `art-requests/candidates/codex-watch-*.png`. `tools/art/watch.py` sets the roman numerals and minute marks on the dial. The two hands are drawn in code. |
| Coins, chain, strap | Computed by `tools/art/sculpt.py`. The chain is a plain curb chain with a swivel and a spring ring, as dealers describe watch chains of about 1910. The coin faces are simplified designs, not reproductions of United States coinage. |
| Snow, dust, steam, a tear, Madame's sign | Drawn in code. |

The short-haired Della series and the winter view through the window in `cascade` were made with OpenAI image generation in Codex under the applicable OpenAI service terms. The short portrait in `art-requests/reference/della-short.png` supplies the face for both expression overlays. The separate compositions in `art-requests/reference/standalone/` are for review. The player uses the aligned versions in `art-requests/incoming/`.

The five paintings in the third batch (`jim-door`, `embrace`, `together`, `della-count` and `combs`) were generated with OpenAI image generation in Codex under the applicable OpenAI service terms. The figure paintings use the project's portraits of Jim and Della as references. The full-size PNGs are in `art-requests/incoming/`.

The fourth batch (`jim-couch`, `della-ask`, `della-keep`, `della-search`, `della-out`, `welcome`) and fifth batch (`flat`, `flat-night`, `vestibule`, `jim-face`) were generated with OpenAI image generation in Codex under the applicable OpenAI service terms. Each used the project references listed in `art-requests/prompts.md`. The night interior was made from the new daylight painting and aligned to it locally. The 1920×1080 PNGs are in `art-requests/incoming/`.

The paintings are machine-assisted. They are not by, and are not presented as by, any historical painter.

## Sound

| | |
|---|---|
| Music | Original score written for this edition (`tools/sound/score.py`), except the carol on Christmas Eve, "We Three Kings" (John Henry Hopkins Jr., 1857, public domain), newly arranged. |
| Instruments | Versilian Studios Chamber Orchestra 2, Community Edition (CC0). |
| Effects and ambience | Synthesised by `tools/sound/foley.py`. No recordings of anyone else's were used. |

## Type

All SIL Open Font License 1.1: Sorts Mill Goudy and Goudy Bookletter 1911 (Barry Schwartz, The League of Moveable Type), Pinyon Script (Nicole Fally), Federo (Olexa Volochay, Cyreal).

## Code

Everything in `app/`, `experiments/` and `tools/` was written for this project. The app has no third-party JavaScript.

`ground.webp` is an early locally made painting of the lamplit room, used only far out of focus as the dark surface under the coins, the card and the watch.
