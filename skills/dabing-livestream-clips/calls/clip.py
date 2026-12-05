#!/usr/bin/env python3
"""Render one selected call from a source-time edit plan. Times are in seconds."""
import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def time_pair(item):
    a, b = item["start"], item["end"]
    if not all(type(v) in (float, int) and math.isfinite(v) for v in (a, b)) or not 0 <= a < b:
        raise ValueError(f"无效时间范围 {a}–{b}")
    return a, b


def load_plan(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    calls = data["calls"]
    if not isinstance(calls, list) or not calls:
        raise ValueError("calls 需要至少一通连麦")
    for call in calls:
        if not isinstance(call["title"], str) or not call["title"].strip():
            raise ValueError("每一通都需要标题")
        spans = [time_pair(s) for s in call["keep"]]
        if not spans or any(a < last for (_, last), (a, _) in zip(spans, spans[1:])):
            raise ValueError("每通至少保留一段，时间顺序不可重叠")
        for cue in call.get("captions", []):
            time_pair(cue)
            if not isinstance(cue["text"], str) or not cue["text"].strip():
                raise ValueError("字幕文字为空")
    return calls


def cues_after_cut(call):
    offset = 0.0
    cues = []
    for span in call["keep"]:
        a, b = time_pair(span)
        for cue in call.get("captions", []):
            left, right = max(a, cue["start"]), min(b, cue["end"])
            if right > left:
                cues.append((offset + left-a, offset + right-a, cue["text"]))
        offset += b-a
    return sorted(cues)


def stamp(t, srt=False):
    scale = 1000 if srt else 100
    seconds, sub = divmod(round(t*scale), scale)
    mins, sec = divmod(seconds, 60)
    hr, minute = divmod(mins, 60)
    if srt:
        return f"{hr:02}:{minute:02}:{sec:02},{sub:03}"
    return f"{hr}:{minute:02}:{sec:02}.{sub:02}"


def write_ass(path, call, style, duration):
    # Fixed event styles and literal text keep the plan independent of ASS markup.
    def literal(s):
        return str(s).replace("\\", "＼").replace("{", "｛").replace("}", "｝").replace("\n", r"\N").replace("\r", "")
    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 720
PlayResY: 1280
WrapStyle: 0
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,sans-serif,38,&H00FFFFFF,&H00FFFFFF,&H00101010,&H50000000,0,0,0,0,100,100,0,0,1,2.5,0,2,35,35,92,1
Style: Head,sans-serif,54,&H00CDEDF9,&H00FFFFFF,&H00112119,&H00000000,-1,0,0,0,100,100,1,0,1,2,0,8,35,35,54,1
Style: Note,sans-serif,31,&H0098B6FF,&H00FFFFFF,&H00112119,&H00000000,0,0,0,0,100,100,0,0,1,2,0,8,40,40,136,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    def event(a, b, name, value):
        events.append(f"Dialogue: 0,{stamp(a)},{stamp(b)},{name},,0,0,0,,{literal(value)}")
    for a, b, value in cues_after_cut(call):
        event(a, b, "Sub", value)
    if style in ("quote", "context"):
        event(0, duration, "Head", call["title"])
        field = "quote" if style == "quote" else "context"
        if not call.get(field):
            raise ValueError(f"此版式需要提供 {field} 字段")
        event(0, duration, "Note", call[field])
    path.write_text(header + "\n".join(events) + "\n", encoding="utf-8")


def render(source, call, style, temp, output):
    if not source.is_file():
        raise ValueError("找不到源视频")
    if not all(shutil.which(x) for x in ("ffmpeg", "ffprobe")):
        raise ValueError("请安装 FFmpeg 和 ffprobe 并加入 PATH")
    probe = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                                     "format=duration:stream=codec_type", "-of", "json", str(source)])
    meta = json.loads(probe)
    if not {"audio", "video"} <= {s["codec_type"] for s in meta["streams"]}:
        raise ValueError("素材需要画面和音轨")
    spans = [time_pair(s) for s in call["keep"]]
    if spans[-1][1] > float(meta["format"]["duration"]) + 0.02:
        raise ValueError("保留区间超过源文件时长")
    duration = sum(b-a for a,b in spans)
    write_ass(temp/"overlay.ass", call, style, duration)
    inputs, filters, labels = [], [], []
    height = 1280 if style == "clean" else 914
    for i, (a, b) in enumerate(spans):
        inputs.extend(["-ss", str(a), "-t", f"{b-a:.6f}", "-i", str(source)])
        filters.append(f"[{i}:v:0]setpts=PTS-STARTPTS,scale=trunc(iw*sar/2)*2:ih,setsar=1,"
                       f"scale=720:{height}:force_original_aspect_ratio=decrease:force_divisible_by=2,"
                       f"pad=720:1280:(ow-iw)/2:(oh-ih)/2:color=0x192924,fps=30,format=yuv420p[v{i}]")
        filters.append(f"[{i}:a:0]asetpts=PTS-STARTPTS,aresample=48000,"
                       f"aformat=channel_layouts=stereo,apad,atrim=duration={b-a:.6f}[a{i}]")
        labels.append(f"[v{i}][a{i}]")
    filters += ["".join(labels) + f"concat=n={len(spans)}:v=1:a=1[v][a]", "[v]ass=overlay.ass[out]"]
    subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", *inputs,
                    "-filter_complex", ";".join(filters), "-map", "[out]", "-map", "[a]",
                    "-c:v", "libx264", "-crf", "20", "-preset", "fast", "-c:a", "aac",
                    "-b:a", "160k", "-movflags", "+faststart", str(output)], cwd=temp, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="cmd", required=True)
    for mode in ("list", "render", "srt"):
        p = subs.add_parser(mode)
        p.add_argument("plan", type=Path)
        if mode != "list":
            p.add_argument("--call", type=int, required=True, help="候选编号，从 1 开始")
            p.add_argument("--out", type=Path, required=True)
        if mode == "render":
            p.add_argument("--source", type=Path, required=True)
            p.add_argument("--style", choices=("clean", "quote", "context"), default="clean")
    args = parser.parse_args()
    calls = load_plan(args.plan)
    if args.cmd == "list":
        for i, call in enumerate(calls, 1):
            spans = [time_pair(s) for s in call["keep"]]
            duration = sum(b-a for a,b in spans)
            print(f"{i}. {call['title']}  |  {stamp(spans[0][0])} – {stamp(spans[-1][1])}  |  净长 {duration:.2f} 秒")
        return
    if not 1 <= args.call <= len(calls):
        raise ValueError("候选编号超出范围")
    call = calls[args.call-1]
    dest = args.out.resolve()
    suffix = ".srt" if args.cmd == "srt" else ".mp4"
    if dest.suffix.lower() != suffix or dest.exists():
        raise ValueError(f"请选择尚不存在的 {suffix} 输出路径")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as stage:
        temp = Path(stage)
        output = temp/("clip"+suffix)
        if args.cmd == "srt":
            with output.open("w", encoding="utf-8") as out:
                for i, (a, b, value) in enumerate(cues_after_cut(call), 1):
                    out.write(f"{i}\n{stamp(a,True)} --> {stamp(b,True)}\n{value}\n\n")
        else:
            render(args.source.resolve(), call, args.style, temp, output)
        os.link(output, dest)
    print(dest)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as err:
        sys.exit(f"剪辑失败：{err}")
