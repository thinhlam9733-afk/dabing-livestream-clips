---
name: dabing-livestream-clips
display_name: 大冰的小屋直播切片剪辑skill
display_name_en: Dabing's Cabin Livestream Clip Editor
description: 将直播回放剪成短片，按功能选择 1 直播连麦或 2 歌手演出。连麦按来电者分段并审原声粗剪，演出按歌曲选连续唱段、对齐歌词并制作可编辑的剪映草稿。
description_zh: 一场回放，两种剪法。选「直播连麦」，按来电者挑段，先听对白粗剪；选「歌手演出」，逐首挑唱段，对齐歌词并生成可编辑的剪映草稿。
description_en: Choose call-in editing or live music editing. Review dialogue rough cuts with captions, or select continuous performances and create editable Jianying projects with timed lyrics.
version: 2.0.0
author: thinhlam9733-afk
examples_zh:
  - 帮我剪这场直播，先让我选连麦还是歌手演出。
  - 选 1。按来电者梳理这段回放，我选一通先看带字幕的粗剪。
  - 选 2。把这场演出按歌曲列出来，比较开头、起势和高潮，选好后每首给我一个剪映草稿。
examples_en:
  - Show me the two editing modes for my livestream.
  - Choose mode 1 and list each caller before cutting a dialogue preview.
  - Choose mode 2 and prepare a separate editable Jianying draft for each selected song.
---

# 大冰的小屋直播切片剪辑skill

## 功能选择

用户只说“直播切片”或交来一场混合直播时，第一条回复显示这个菜单：

> 这次想剪哪一类？回复编号即可。  
> **1 · 直播连麦**　按来电者挑一通，先看带原声和字幕的粗剪。  
> **2 · 歌手演出直播**　按歌曲挑唱段，保留同期演唱，逐首做剪映草稿。

已经说“剪连麦”“剪演出”、给出编号或明确指定任务，直接进入对应模式。编号始终按当前问题理解；进入演出模式后，用“字幕风格 1–4”区分下一层选择。用户要求两类都剪时，先盘点两类的原片范围，为对白和演出分别建表。不要把唱词间的换气当成对白空白删掉。

## 1 · 直播连麦

读取[连麦剪辑流程](references/calls.md)。先按实际换人列候选，核对本次片段，交付带原声的可播放粗剪。按反馈调整切点与字幕，再导出用户选择的竖屏 MP4 与 SRT。用户明确给出范围时可从该范围开始。

## 2 · 歌手演出直播

读取[演出剪辑流程](references/performance.md)。先盘点歌曲，确认本次要剪的歌和字幕风格，再比较原开头、起势与高潮，选择连续唱段，保留乐句、尾音、乐器余音及同期画面。默认逐首交付可编辑剪映草稿；成片从审过的草稿导出。

两个模式的入口和数据文件均相对于本技能目录。源素材和输出放在用户工作目录，计划中保留原片时间基准。
