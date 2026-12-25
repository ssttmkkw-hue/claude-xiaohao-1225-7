# 给在这个仓库里工作的代理

《麦琪的礼物》有声插图版。分工：**Codex 负责美术**，其余（文字、旁白、音乐、动画、程序）已完成。

- 这是一部精美的有声书：画少而安静，男女主角始终是同一个人。美术任务从 [`ART_BRIEF.md`](ART_BRIEF.md) 开始：黛拉的脸已定稿（窗前侧脸，`art-requests/reference/della-window.png`），六批都已完成，暂时没有要画的。清单在 `art-requests/shots.json`。
- 交图只放 `art-requests/incoming/`，再运行 `python3 tools/art/intake.py`。不要手改 `app/works/magi/art/` 和 `app/works/magi/data/maps.js`，它们由脚本生成。
- 美术任务不要改 `app/engine/`、`app/works/magi/*.js`、`data/timing.js`、`data/notes.js`、音频和 `source/`。如果某幅画必须改镜头位置，在提交说明里写清楚。
- 小说原文一个字都不能改。
- **网址不能变**：`https://ssttmkkw-hue.github.io/claude-xiaohao-1225-7/app/` 已经由仓库主人分享到微信朋友圈。不要改名、移动或删除 `app/`、`app/index.html`、`app/share.jpg`、根目录的 `index.html` 和 `.nojekyll`；内容可以照常更新。
- 不要使用另外计费的生图、语音或模型接口，除非仓库主人明确同意。
- 没有在浏览器里看过的画，不要说已经检查过。
