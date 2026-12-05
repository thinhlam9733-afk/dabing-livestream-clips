# 大冰的小屋直播切片剪辑skill

![直播切片 · 连麦与演出双模式](docs/cover.png)

把直播回放交给助手，说 **“帮我剪这场直播”**。如果已经知道要剪哪种，也可以直接说“剪第二通连麦”或“剪歌手演出”。

| 1 · 直播连麦 | 2 · 歌手演出直播 |
| --- | --- |
| 按来电者找出完整的一问一答，先听粗剪，再决定停顿和字幕怎么改。 | 按歌曲比较原开头、情绪起势和高潮，选连续唱段，保留尾音和乐器余音。 |
| [![连麦模式样片](docs/quote.jpg)](examples/calls/quote.mp4) | [![演出模式样片](docs/performance.jpg)](examples/performance/preview.mp4) |
| **交付**　9:16 原声 MP4、可编辑 SRT、剪辑单。可选原声粗剪、金句标题、人物提示。 | **交付**　每首一个可编辑剪映草稿、歌词时间表、选段理由。可选白字淡入、留白宋体、暖双色手写、红白叠字。 |
| [播放 13 秒模拟来电](examples/calls/quote.mp4) · [查看连麦剪辑单](examples/calls/calls.json) | [播放 8 秒演出排版样片](examples/performance/preview.mp4) · [查看歌曲剪辑单](examples/performance/songs.json) |

连麦示例是原创对白与插画、合成语音。演出示例《四拍之后》采用原创合成旋律、哼唱音色与吉他插画，便于对照字幕和余音。处理真实直播时沿用录制的现场声。

## 安装后怎么用

**WorkBuddy**　下载 Release 中的 `dabing-livestream-clips-workbuddy.zip`，在「专家·技能·连接器 → 技能 → 添加技能 → 上传技能」选择该文件。[下载综合版](https://github.com/thinhlam9733-afk/dabing-livestream-clips/releases/latest)

**Codex**　将 [skills/dabing-livestream-clips](skills/dabing-livestream-clips) 整个目录放进 `~/.codex/skills/`，新开对话。安装一个技能即可使用两个模式。

> 选 1。帮我找出这场回放的每一通来电，我选好后先看带字幕的粗剪。

> 选 2。把今晚的演出按歌列出来。先剪第一首，字幕用留白宋体，给我可编辑的剪映草稿。

## 在本地复现样例

从仓库根目录运行。需要 Python 3.9+、FFmpeg、ffprobe 和中文字体。连麦渲染使用 libass 与 libx264；演出模式另需 Pillow、fontTools。剪映草稿流程使用 macOS、Swift 工具链和当前剪映版本能打开的本机模板。

```sh
skill=skills/dabing-livestream-clips
python3 "$skill/calls/clip.py" list examples/calls/calls.json
python3 "$skill/calls/clip.py" render examples/calls/calls.json --source examples/calls/source.mp4 --call 1 --style quote --out my-call.mp4

python3 "$skill/performance/scripts/render_clips.py" examples/performance/source.mp4 examples/performance/songs.json my-song-preview --check-only
python3 "$skill/performance/scripts/render_clips.py" examples/performance/source.mp4 examples/performance/songs.json my-song-preview
```

连麦字幕跟随保留区间自动移位。演出字幕按每句实唱的起止对齐，观众补镜保留连续原声。命令行使用已标注的时间码；在助手中使用时，先从素材或时间码转写完成盘点。[连麦操作手册](skills/dabing-livestream-clips/references/calls.md) · [演出操作手册](skills/dabing-livestream-clips/references/performance.md) · [剪映草稿导出](skills/dabing-livestream-clips/performance/references/jianying.md)
