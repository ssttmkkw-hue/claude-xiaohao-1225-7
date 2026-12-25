# 给在这个仓库里工作的代理

《麦琪的礼物》有声插图版。分工：**Codex 负责美术**，其余（文字、旁白、音乐、动画、程序）已完成。

- 这是一部精美的有声书：画少而安静，男女主角始终是同一个人。美术任务从 [`ART_BRIEF.md`](ART_BRIEF.md) 开始：黛拉的脸已定稿（窗前侧脸，`art-requests/reference/della-window.png`），前五批都已完成；**现在要画第六批：Jim 的金表（3 张）**，要求在 `ART_BRIEF.md`，交到 `art-requests/candidates/`。清单在 `art-requests/shots.json`。
- 交图只放 `art-requests/incoming/`，再运行 `python3 tools/art/intake.py`。不要手改 `app/works/magi/art/` 和 `app/works/magi/data/maps.js`，它们由脚本生成。
- 美术任务不要改 `app/engine/`、`app/works/magi/*.js`、`data/timing.js`、`data/notes.js`、音频和 `source/`。如果某幅画必须改镜头位置，在提交说明里写清楚。
- 小说原文一个字都不能改。
- 不要使用另外计费的生图、语音或模型接口，除非仓库主人明确同意。
- 没有在浏览器里看过的画，不要说已经检查过。
