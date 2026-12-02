"""script.json から縦型動画(1080x1920)を作る。
文字カード(Pillow) + 読み上げ(edge-tts) + 結合(ffmpeg)。"""
import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
]
OUT = Path("output")
TMP = OUT / "tmp"


def load_font(size):
    for p in FONT_CANDIDATES:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    raise SystemExit("日本語フォントが見つかりません(fonts-noto-cjk を入れてください)")


def wrap(draw, text, font, max_w):
    lines, cur = [], ""
    for ch in text:
        if draw.textlength(cur + ch, font=font) > max_w:
            lines.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines


def draw_block(draw, lines, font, y, fill, line_gap):
    for line in lines:
        w = draw.textlength(line, font=font)
        draw.text(((W - w) / 2, y), line, font=font, fill=fill)
        y += font.size + line_gap
    return y


def render_card(scene, index, total, path):
    img = Image.new("RGB", (W, H), scene.get("color", "#1b1b3a"))
    d = ImageDraw.Draw(img)
    head_font, body_font, small = load_font(84), load_font(54), load_font(34)

    y = 260
    y = draw_block(d, wrap(d, scene["heading"], head_font, W - 160), head_font, y, "#ffd23f", 20)
    y += 90
    draw_block(d, wrap(d, scene["text"], body_font, W - 200), body_font, y, "#ffffff", 26)

    # 進捗バー
    d.rectangle([80, H - 220, W - 80, H - 208], fill="#ffffff33")
    d.rectangle([80, H - 220, 80 + (W - 160) * (index + 1) // total, H - 208], fill="#ffd23f")
    d.text((80, H - 160), "※この動画はAIで生成した音声を含みます", font=small, fill="#cccccc")
    img.save(path)


async def tts(text, voice, rate, path):
    await edge_tts.Communicate(text, voice, rate=rate).save(str(path))


def duration(path):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def main():
    data = json.loads(Path("script.json").read_text(encoding="utf-8"))
    voice = data.get("voice", "ja-JP-NanamiNeural")
    rate = data.get("rate", "+10%")
    scenes = data["scenes"]
    TMP.mkdir(parents=True, exist_ok=True)

    clips = []
    for i, s in enumerate(scenes):
        png, mp3, mp4 = TMP / f"{i:02}.png", TMP / f"{i:02}.mp3", TMP / f"{i:02}.mp4"
        render_card(s, i, len(scenes), png)
        asyncio.run(tts(s["text"], voice, rate, mp3))
        dur = duration(mp3) + 0.6
        subprocess.run(
            ["ffmpeg", "-y", "-loop", "1", "-i", str(png), "-i", str(mp3),
             "-t", f"{dur:.2f}", "-r", "30", "-c:v", "libx264", "-tune", "stillimage",
             "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "44100", "-ac", "2", str(mp4)],
            check=True, capture_output=True)
        clips.append(mp4)
        print(f"scene {i + 1}/{len(scenes)} {dur:.1f}s")

    lst = TMP / "list.txt"
    lst.write_text("".join(f"file '{c.name}'\n" for c in clips), encoding="utf-8")
    final = OUT / "video.mp4"
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(lst),
                    "-c", "copy", str(final)], check=True, capture_output=True)
    print(f"完成: {final} ({duration(final) / 60:.1f}分)")


if __name__ == "__main__":
    main()
