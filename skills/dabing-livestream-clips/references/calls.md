# 直播连麦

1. 审听本地视频或读取带时间码的转写，按来电者建立候选，写上主题、原片起止与可剪时长。同一人换话题时仍算一通。缺少转写时可用可访问的本地转写工具，也可请用户提供时间范围。
2. 用户选一通后，保留问题、指代对象和回应。重复或过长空白可删，回答前有意义的停顿保留。按[字段示例](call-plan.md)写 calls.json。keep 与 captions 都是原片绝对秒数。
3. 从技能目录执行下列命令。clean 用于看画面、听接话、校对字幕。给用户播放预览并按反馈修订，批准后使用同一版剪辑单做正式包装。

```sh
python3 calls/clip.py list calls.json
python3 calls/clip.py render calls.json --source replay.mp4 --call 1 --style clean --out rough.mp4
python3 calls/clip.py render calls.json --source replay.mp4 --call 1 --style quote --out final.mp4
python3 calls/clip.py srt calls.json --call 1 --out final.srt
```

金句标题版用 quote 显示一句经过核对的原话；人物提示版用 context 说明人物关系。先听开头与结尾，检查跨切点的字幕。命令行根据已有标注执行，输出 H.264/AAC 竖屏文件。运行需 Python、FFmpeg（libass、libx264）、ffprobe 和中文字体。
