#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""一键 MV 制作（MiniMax H3 Ref2VA + TaoMate HD 数字人 + SOL 稀疏注意力）。
每段 10 秒 = 成片 240 帧（24fps）。

只依赖 ComfyUI HTTP API（/system_stats /object_info /upload /prompt /history /view）
+ 本机 ffmpeg。换歌、换人、换画幅都不改代码：参数全在 project.json 里。

子命令
  oneshot   一条命令出片：歌 + 定妆图 → 切段 → 每段提示词 → 渲染 → 逐段 240 帧归一 → 合成整片
  init      只切段、写 project.json（提示词可按镜头库自动填）
  prompts   只补写每段提示词（--mode auto 镜头库 / qwen 用工作流里的视觉模型看图写）
  build     只产出每段工作流 JSON（不入队、不渲染，可在 ComfyUI 里拖进去看/改）
  run       渲染 + 合成（可 --only 1 先试一段，可断点续跑）
  assemble  用已下载的分段重新合成（渲染没坏、只是拼接失败时用）
  verify    校验每段是否正好 240 帧、成片总帧数是否正确
  status    看每段队列/历史状态
  doctor    环境体检（ComfyUI 在线 / 节点在 / 模型在 / ffmpeg 在）

典型三击
  python -u mv_build.py doctor
  python -u mv_build.py oneshot --song 歌.mp3 --image 定妆.png --name 我的MV --out "G:\\我的MV"
  python -u mv_build.py run --project mv.json --only 1     # 先验一段再整片

说明：纯标准库、不调 MCP、不装依赖。Python 用 ComfyUI 自带解释器即可
（G:\\ComfyUI_portable_TE_v260619\\python_embeded\\python.exe），系统 python 也行。
"""
from __future__ import annotations

import argparse
import json
import math
import mimetypes
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

BASE_DIR = Path(__file__).resolve().parent
SKILL_DIR = BASE_DIR.parent

DEFAULT_URL = "http://127.0.0.1:7188"
DEFAULT_TEMPLATE = "mv_10s_template.json"
QWEN_TEMPLATE = "mv_qwen_prompt_template.json"

# ---- 分段规格（本技能的核心承诺）--------------------------------------------
TARGET_FPS = 24
SEG_SECONDS = 10.0          # 每段 10 秒
SEG_FRAMES = 240            # 10s × 24fps = 240 帧（成片每段帧数，硬校验）
GRID_RESIDUE = 5            # H3 要求 length % 17 == 5
GRID_STEP = 17
# SelfLift 流的原生画幅/像素（画布与脚本默认值保持一致）
ASPECT_DEFAULT = "9:16 (Portrait Widescreen)"
MP_DEFAULT = 1.2

# 模板固定节点 id（见 assets/mv_10s_template.json ← Selflift数字人.json）
N_IMG = "36"           # LoadImage      参考图
N_COND = "42"          # MiniMaxH3ReferenceToVideo
N_AUDIO = "34"         # LoadAudio      整首歌
N_TRIM = "85"          # TrimAudioDuration
N_SAMPLER = "96"       # SelfLiftAvatarH3Sampler（seed/cfg/lowres_scale/transition_step）
N_SCHED = "51"         # BasicScheduler（steps）
N_SAVE = "65"          # VHS_VideoCombine
N_RES = "61"           # ResolutionSelector
N_SEC = "201"          # PrimitiveFloat 本段秒数（脚本新增）
N_FRAMES = "71"        # ComfyMathExpression 秒→帧（17n+5）
N_VIDEO = "64"         # VAEDecode
N_CLEANUP = "200"      # VRAM_Debug（脚本新增：每段结束清显存）

# 提示词工作流节点 id（见 assets/mv_qwen_prompt_template.json）
Q_IMG = "7"
Q_INFER = "31"         # QwenTE_ImageInfer 看图写提示词
Q_MODEL = "32"         # QwenTE_ModelLoader
Q_SKILL = "34"         # QwenTE_SkillLoader (h3-prompt-writing)
Q_PREVIEW = "28"       # PreviewAny  ← 提示词文本

MIN_SEG_FRAMES = 124   # 官方训练区间下沿（≈5.2s）；更短的一段会退化
GRID_MAX_FRAMES = 362  # 官方训练区间上沿（≈15.1s）；再长会退化
TAIL_MIN_SEC = 5.0     # 尾巴不足这么久就向后借时间窗，再裁头部（仅在无法并入前段时）
TAIL_DROP_SEC = 0.4    # 尾巴短于这个值直接丢弃（避免 0.2s 碎片段）

CORE_NODES = [
    "UNETLoader", "LoraLoaderModelOnly", "ModelAttentionBackend", "CLIPLoader",
    "VAELoader", "MiniMaxH3ReferenceToVideo", "LoadAudio", "TrimAudioDuration",
    "LTXVAudioVAEEncode", "SolidMask", "SetLatentNoiseMask", "LTXVConcatAVLatent",
    "ConditioningZeroOut", "LTXVSeparateAVLatent", "VAEDecode",
    "ResolutionSelector", "ComfyMathExpression", "BlockSparseAttention",
    "MiniMaxChunkFeedForward", "SelfLiftAvatarH3Sampler",
    "KSamplerSelect", "BasicScheduler", "PrimitiveFloat", "VHS_VideoCombine",
]
OPTIONAL_NODES = ["ModelPreviewOverrideKJ", "VRAM_Debug", "QwenTE_ImageInfer"]

# ---- 提示词骨架（逐字取自用户新版工作流节点 8 的固定提示词）-------------------
# 固定句：完全照抄 = --prompt-style fixed
PROMPT_FIXED = (
    "Use <Picture 1> as the identity, hairstyle, clothing and background reference. "
    "A single continuous medium close-up of the same woman speaking directly to camera. "
    "Subtle natural head movement, blinking and micro-expressions, stable face and costume, "
    "accurate lip sync driven by the provided source audio. Keep the camera mostly static. "
    "No cuts, no split screen, no text, no subtitles, no overlays, no extra people."
)
# 可变化的三段式：头（身份锚点）+ 镜头/表演/光/环境 + 锁（脸与服装稳定、口型由音频驱动）+ 负面约束
PROMPT_HEAD = "Use <Picture 1> as the identity, hairstyle, clothing and background reference."
PROMPT_LOCK = ("Stable face and costume, natural micro-expressions, "
               "accurate lip sync driven by the provided source audio.")
PROMPT_NEG = ("No cuts, no split screen, no text, no subtitles, no overlays, no extra people.")

# ---- 英文镜头库（默认）：与用户工作流同一种语感，一段 = 一镜 = 一个表演节拍 ----
SHOT_LIBRARY_EN = [
    dict(shot="A single continuous medium close-up of the same woman singing directly to camera, "
              "the lens pushing in very slowly.",
         perf="subtle natural head movement, blinking and micro-expressions, "
              "shoulders rising gently with the beat",
         light="soft key light from the upper side, one cheek falling into shadow that breathes with the phrases",
         env="shallow depth of field, background drifting slowly, faint dust in the air",
         camera="Keep the push-in slow and steady."),
    dict(shot="A single continuous medium shot of the same woman stepping half a pace closer to the lens while singing.",
         perf="she tucks a loose strand of hair behind her ear, the other hand lifting at her chest on the beat",
         light="key light brightening and warming, a warm rim outlining her shoulders",
         env="background highlights falling into soft bokeh that breathe slowly",
         camera="The camera retreats slightly to hold the half-body framing."),
    dict(shot="A single continuous side close-up of the same woman, the camera arcing a quarter circle around her.",
         perf="she tilts her head back for a high note, neck and jawline tightening, one palm pressed to her chest",
         light="cool backlight rimming her silhouette, warm fill placing a short shadow beneath the chin",
         env="dust and thin haze visible in the backlight, contrast kept high",
         camera="Keep the arc smooth and continuous."),
    dict(shot="A single continuous full-body wide shot of the same woman from a slightly low angle, camera locked off.",
         perf="she sings while turning slowly in place, hem and hair carried by the movement",
         light="overhead light shifting between cool and warm with the beat, stripes reflecting off the floor",
         env="the environment fully visible, headroom left above her",
         camera="Keep the camera static."),
    dict(shot="A single continuous close-up of the same woman from slightly above eye level.",
         perf="she sings quietly with eyes half closed, lashes trembling, lips opening slowly",
         light="single hard side light, half the face in shadow, highlights on the nose bridge and lips",
         env="background fully blurred into darkness with a soft halo",
         camera="Keep the camera still."),
    dict(shot="A single continuous medium close-up over her shoulder, the same woman turning toward the lens while singing.",
         perf="she takes one step forward, fingertips touching her collarbone",
         light="cool ambient light with a warm key from the front",
         env="a blurred horizontal structure frames the edge of the shot",
         camera="The camera drifts gently with her step."),
    dict(shot="A single continuous half-body shot of the same woman, framing off to the side, camera locked off.",
         perf="both hands lifting in a small rhythmic motion, her head tilting up then settling back down as she sings",
         light="soft fill bouncing up from below, cool edge light along her contour",
         env="slow moving bands of light and shadow in the background",
         camera="Keep the camera static."),
    dict(shot="A single continuous medium shot of the same woman, the camera drifting backwards slowly.",
         perf="at the emotional peak she leans slightly forward, holding the lens with her eyes, brow faintly tightening",
         light="key light concentrated on her face, the surroundings falling darker",
         env="background detail sinking into shadow with only a few specular highlights",
         camera="Keep the backward drift slow and steady."),
]
# 末段收束（英文）
SHOT_LAST_EN = dict(
    shot="A single continuous medium close-up of the same woman, the camera pulling back slowly.",
    perf="she finishes the last line, holds the final note, turns her eyes back to the lens, "
         "then lowers her head and settles",
    light="key light dimming from the top, leaving only a thread of rim light",
    env="the environment receding into darkness",
    camera="Keep the pull-back slow and steady.",
)

# ---- 中文镜头库（可选，--prompt-lang zh）--------------------------------------
SHOT_LIBRARY_ZH = [
    # (景别+机位, 演唱动作, 光, 环境/氛围)
    ("正面中景，镜头极缓慢推近",
     "抬眼看着镜头开口唱，肩膀随节拍轻轻起伏，重心微微前后移动",
     "侧上方的主光柔和，脸颊一侧渐入阴影，随乐句明暗起伏",
     "浅景深，背景缓慢平移，空气里有细微浮尘"),
    ("中景，人物向前半步靠近镜头",
     "边唱边抬手把垂落的发丝拨到耳后，另一只手随节奏在胸前轻抬",
     "主光变亮、色温转暖，轮廓从背后勾出一道暖边",
     "背景高光点虚化成光斑，缓慢呼吸式缩放"),
    ("侧面近景，镜头绕人物移动约四分之一圈",
     "仰头唱到高音，脖颈与下颌线条绷起，手掌贴在胸口",
     "背后冷色追光打出轮廓，前方暖光在下巴投出短影",
     "逆光里有细尘与轻烟，画面对比度偏高"),
    ("全身全景，略低机位固定",
     "在场地中央边唱边缓慢转身，衣摆与发丝被带动",
     "顶光随鼓点一格格切换冷暖，地面反射出条纹光",
     "环境结构完整可见，画面上方留出空间"),
    ("近景偏特写，机位略高于视线",
     "低声唱，眼睛半闭，睫毛轻颤，嘴唇缓慢开合",
     "单侧硬光，半边脸没入暗部，高光落在鼻梁与唇上",
     "背景完全虚化成暗色，只有一圈柔光晕"),
    ("中近景，肩后越肩机位",
     "转头看向镜头方向，边唱边向前一步，手指点在锁骨位置",
     "环境光偏冷，人物被前方一盏暖色主光照亮",
     "前景有虚化的横向结构作为框边"),
    ("半身固定机位，构图偏侧",
     "双手抬起随节拍做小幅律动，唱歌时微微仰头再低回",
     "光从下方反射上来，形成柔和的填充光，边缘有冷色勾边",
     "背景有缓慢移动的光影条纹"),
    ("正面中景，镜头缓慢后撤",
     "唱到情绪高点，微微前倾，视线锁住镜头，眉头轻皱",
     "主光集中打在脸上，四周逐渐压暗",
     "环境细节退到暗部，只留零星高光"),
]


# ---------------------------------------------------------------- 基础工具
def frames_for(seconds: float) -> int:
    """本段要渲染的帧数：先吸附到 H3 的 17k+5 网格。

    10s → round(240) = 240 → 240 % 17 = 2 → 补 3 帧 → 243（10.125s）。
    成片时裁掉尾部 3 帧，得到正好 240 帧（10.000s）。模板里的
    ComfyMathExpression 用的是同一条公式，脚本和画布不会打架。
    """
    raw = max(GRID_RESIDUE, int(math.floor(seconds * TARGET_FPS + 0.5)))
    return raw + (GRID_RESIDUE - raw % GRID_STEP) % GRID_STEP


def out_frames_for(seconds: float) -> int:
    """成片里这一段应有的帧数（10s → 240）。"""
    return int(math.floor(seconds * TARGET_FPS + 0.5))


def deepcopy(obj):
    return json.loads(json.dumps(obj))


def which_ffmpeg(explicit: str = "") -> tuple[str, str]:
    """返回 (ffmpeg, ffprobe)。顺序：显式参数 → 环境变量 → 常见安装位 → PATH。"""
    cands = []
    if explicit:
        p = Path(explicit)
        cands.append((p, p.with_name("ffprobe" + p.suffix)))
    env = os.environ.get("FFMPEG") or os.environ.get("FFMPEG_BIN")
    if env:
        p = Path(env)
        cands.append((p, p.with_name("ffprobe" + p.suffix)))
    for root in (r"G:\ffmpeg", r"C:\ffmpeg", r"C:\Program Files\ffmpeg\bin",
                 r"G:\ComfyUI_portable_TE_v260619\ComfyUI\ffmpeg\bin",
                 r"G:\ComfyUI_portable_TE_v260619\python_embeded\ffmpeg-bin"):
        cands.append((Path(root) / "ffmpeg.exe", Path(root) / "ffprobe.exe"))
    for a, b in cands:
        if a.exists():
            return str(a), (str(b) if b.exists() else "")
    f = shutil.which("ffmpeg")
    return (f or "ffmpeg"), (shutil.which("ffprobe") or "ffprobe")


def probe_duration(ffprobe: str, path: Path) -> float:
    cmd = [ffprobe or "ffprobe", "-v", "error", "-show_entries", "format=duration",
           "-of", "default=nw=1:nk=1", str(path)]
    out = subprocess.run(cmd, capture_output=True, text=True)
    txt = (out.stdout or "").strip().splitlines()
    if not txt:
        raise RuntimeError(f"ffprobe 读不到时长：{path}\n{out.stderr[:400]}")
    return float(txt[0])


def probe_json(ffprobe: str, path: Path) -> dict:
    cmd = [ffprobe or "ffprobe", "-v", "error", "-show_entries",
           "format=duration:stream=index,codec_type,codec_name,width,height,r_frame_rate,nb_frames",
           "-of", "json", str(path)]
    out = subprocess.run(cmd, capture_output=True, text=True)
    try:
        return json.loads(out.stdout or "{}")
    except Exception:
        return {}


def probe_video_frames(ffprobe: str, path: Path) -> int | None:
    """读视频帧数（先信 nb_frames，缺了就用 duration×fps 估算）。"""
    info = probe_json(ffprobe, path)
    for s in info.get("streams", []):
        if s.get("codec_type") != "video":
            continue
        nb = s.get("nb_frames")
        if nb not in (None, "", "N/A"):
            try:
                return int(nb)
            except Exception:
                pass
        fr = s.get("r_frame_rate") or "24/1"
        try:
            num, den = fr.split("/")
            fps = float(num) / float(den or 1)
        except Exception:
            fps = float(TARGET_FPS)
        dur = float((info.get("format") or {}).get("duration") or 0)
        if dur:
            return int(round(dur * fps))
    return None


def run(cmd: list) -> None:
    p = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    if p.returncode != 0:
        raise RuntimeError(f"命令失败 ({p.returncode}): {' '.join(map(str, cmd))}\n"
                           f"{(p.stderr or '')[-1500:]}")


# ---------------------------------------------------------------- HTTP
def http_json(url: str, payload=None, timeout=60):
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        body = r.read().decode("utf-8", "replace")
    return json.loads(body) if body.strip() else {}


def http_get_status(url: str, timeout=20):
    try:
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return None


def check_server(url: str) -> dict:
    return http_json(url.rstrip("/") + "/system_stats", timeout=20)


def comfy_input_dir(url: str) -> Path | None:
    """从 /system_stats 的 argv 推 ComfyUI 根目录 → input/（上传失败时的兜底）。"""
    try:
        st = check_server(url)
        argv = (st.get("system") or {}).get("argv") or []
        for a in argv:
            if isinstance(a, str) and a.lower().endswith("main.py"):
                return Path(a).resolve().parent / "input"
    except Exception:
        pass
    return None


def upload_asset(url: str, path: Path, field: str = "image") -> str:
    """把本地文件塞进 ComfyUI input/，返回 LoadImage / LoadAudio 能用的文件名。"""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"资产不存在：{path}")
    boundary = "----mv" + uuid.uuid4().hex
    ctype = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    chunks = []

    def add(text: str):
        chunks.append(text.encode("utf-8"))

    add(f"--{boundary}\r\nContent-Disposition: form-data; name=\"type\"\r\n\r\ninput\r\n")
    add(f"--{boundary}\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n")
    add(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{field}\"; "
        f"filename=\"{path.name}\"\r\nContent-Type: {ctype}\r\n\r\n")
    chunks.append(path.read_bytes())
    add(f"\r\n--{boundary}--\r\n")
    body = b"".join(chunks)
    req = urllib.request.Request(
        url.rstrip("/") + "/upload/image", data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            info = json.loads(r.read().decode("utf-8", "replace"))
        name = info.get("name") or path.name
        sub = info.get("subfolder") or ""
        return f"{sub}/{name}" if sub else name
    except Exception as e:
        inp = comfy_input_dir(url)
        if inp and inp.is_dir():
            shutil.copy2(path, inp / path.name)
            print(f"[兜底] 上传接口不可用（{e}），已直接复制到 {inp}")
            return path.name
        raise RuntimeError(f"上传失败：{e}") from e


def submit(url: str, workflow: dict) -> str:
    try:
        r = http_json(url.rstrip("/") + "/prompt",
                      {"prompt": workflow, "client_id": str(uuid.uuid4())}, timeout=120)
    except urllib.error.HTTPError as e:
        body = ""
        try:
            body = e.read().decode("utf-8", "replace")
        except Exception:
            pass
        raise RuntimeError(f"入队被拒 HTTP {e.code}：{body[:2000]}") from e
    if "prompt_id" not in r:
        raise RuntimeError(f"入队被拒：{json.dumps(r, ensure_ascii=False)[:800]}")
    return r["prompt_id"]


def history(url: str, pid: str):
    try:
        h = http_json(f"{url.rstrip('/')}/history/{pid}", timeout=60)
    except Exception:
        return None
    return h.get(pid)


def wait_prompt(url: str, pid: str, timeout: float, interval: float = 4.0):
    """等一个 prompt 结束，返回 (entry | None, status_str)。"""
    deadline = time.time() + timeout
    last = "?"
    while time.time() < deadline:
        entry = history(url, pid)
        if entry:
            status = ((entry.get("status") or {}).get("status_str") or "?").lower()
            last = status
            if status in ("success", "error", "failed"):
                return entry, status
        time.sleep(interval)
    return None, last


def first_output(entry: dict):
    for _nid, node in (entry.get("outputs") or {}).items():
        for kind in ("videos", "gifs", "images"):
            for it in node.get(kind) or []:
                if isinstance(it, dict) and it.get("filename"):
                    return it
    return None


def download_view(url: str, item: dict, dest: Path):
    q = urllib.parse.urlencode({"filename": item["filename"],
                                "subfolder": item.get("subfolder", ""),
                                "type": item.get("type", "output")})
    dest.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(f"{url.rstrip('/')}/view?{q}", timeout=900) as r, \
            open(dest, "wb") as f:
        shutil.copyfileobj(r, f)
    return dest


# ---------------------------------------------------------------- 项目与切段
def load_project(path: Path) -> dict:
    proj = json.loads(Path(path).read_text(encoding="utf-8"))
    proj.setdefault("comfyui_url", DEFAULT_URL)
    proj.setdefault("template_file", DEFAULT_TEMPLATE)
    proj.setdefault("segment_seconds", SEG_SECONDS)
    proj.setdefault("aspect_ratio", ASPECT_DEFAULT)
    proj.setdefault("megapixels", MP_DEFAULT)
    proj.setdefault("ref_image_size", "max")
    proj.setdefault("steps", 8)
    proj.setdefault("cfg", 1.0)
    proj.setdefault("low_scale", 0.5)
    proj.setdefault("transition_step", 5)
    proj.setdefault("base_seed", 666)
    proj.setdefault("cleanup", "full")
    proj.setdefault("output_dir", "")
    proj.setdefault("segments", [])
    return proj


def save_project(path: Path, proj: dict):
    Path(path).write_text(json.dumps(proj, ensure_ascii=False, indent=2), encoding="utf-8")


def plan_segments(duration: float, seg_seconds: float) -> list:
    """把一首歌切成「每段 frames = 17n+5」的段，且**不做任何裁剪**。

    规则（本技能的核心承诺）：
    - 每段帧数严格满足 `frames % 17 == 5`，段长 = frames / 24（10s 档 = 243 帧 = 10.125s）；
    - 段 i 的音频窗 = [前面各段时长之和, +本段时长) —— 与成片时间轴严格对齐，所以不会漂移；
    - 尾料不足 `MIN_SEG_FRAMES`（5.17s）时**并入前一段**（上限 `GRID_MAX_FRAMES`=362 帧），
      仍然满足 17n+5；只有并入会超上限时才退回"尾段最小 124 帧"（极少见）。
    """
    if duration <= 0:
        raise ValueError("歌曲时长无效")
    target_frames = frames_for(seg_seconds)
    segs = []
    start = 0.0
    guard = 0
    while duration - start > TAIL_DROP_SEC and guard < 4096:
        guard += 1
        remain = duration - start
        fr = target_frames if remain >= target_frames / TARGET_FPS - 1e-6 else frames_for(remain)
        dur = fr / TARGET_FPS
        segs.append({"idx": len(segs) + 1, "audio_start": round(start, 4),
                     "audio_dur": round(dur, 4), "frames": fr})
        start = round(start + dur, 4)

    # 尾段短于 H3 下沿 → 并入前一段（保持 17n+5，且不裁剪）
    if len(segs) > 1 and segs[-1]["frames"] < MIN_SEG_FRAMES:
        merged = frames_for(segs[-2]["audio_dur"] + segs[-1]["audio_dur"])
        if merged <= GRID_MAX_FRAMES:
            segs[-2]["frames"] = merged
            segs[-2]["audio_dur"] = round(merged / TARGET_FPS, 4)
            segs.pop()
        else:
            segs[-1]["frames"] = MIN_SEG_FRAMES
            segs[-1]["audio_dur"] = round(MIN_SEG_FRAMES / TARGET_FPS, 4)

    for s in segs:
        s["video_sec"] = round(s["frames"] / TARGET_FPS, 4)
        s["out_ss"] = 0.0
        # 渲染帧永远 17n+5；但最后一段的窗口可能超出歌曲末尾 ——
        # 那份「多出来的时间」在渲染时由静音补齐（见 ensure_padded_audio），
        # 成片里则裁掉，所以末段 out_t/out_frames 可以小于渲染帧。
        visible = min(s["video_sec"], max(0.0, duration - s["audio_start"]))
        s["out_t"] = round(visible, 4)
        s["out_frames"] = int(round(visible * TARGET_FPS))
        s["padded"] = round(s["video_sec"] - visible, 4)   # 需要补静音的秒数（0=不需要）
        s.setdefault("prompt", "")
        s.setdefault("lyric", "")
        s.setdefault("status", "new")
        s["seed"] = s.get("seed") or 0
    return segs


def _cap(text: str) -> str:
    t = (text or "").strip().rstrip(".")
    return (t[:1].upper() + t[1:]) if t else t


def compose_prompt_en(spec: dict) -> str:
    """英文多句骨架：身份锚点 + 镜头句 + 表演句 + 光影/环境句 + 稳定锁 + 机位 + 负面约束。"""
    shot = _cap(spec["shot"]) + "."
    perf = _cap(spec["perf"]) + "."
    look = _cap(f"{spec['light']}, {spec['env']}") + "."
    return f"{PROMPT_HEAD} {shot} {perf} {look} {PROMPT_LOCK} {spec['camera']} {PROMPT_NEG}"


def compose_prompt_zh(item) -> str:
    shot, act, light, env = item
    anchor = ("人物、服装、妆容、肤色与纹路与参考图保持一致，完整头部在画内，"
              "一个连续镜头不切换")
    return f"{shot}。图中的女人{act}。{light}。{env}。{anchor}。"


# ---- 词库（20 镜头词 / 21 光影 / 4 环境细节）：assets/lexicon.json -------------
LEXICON_FILE = "lexicon.json"
PROMPT_KEEP = "Keep the same person, hairstyle, clothing and background as the reference image."


def _add_lexicon_args(p) -> None:
    """给子命令加词库开关（三套词表：20 镜头词 / 21 光影 / 4 环境细节）。"""
    p.add_argument("--lexicon", action="store_true",
                   help="用词库组合提示词（20 镜头词 × 21 光影 × 4 细节，按段轮转）")
    p.add_argument("--shot", default=None, help="锁定镜头词（编号或中文名，如 10 或 全身）")
    p.add_argument("--light", default=None, help="锁定光影（编号或中文名，如 21 或 黄金时刻）")
    p.add_argument("--detail", default=None, help="锁定环境细节（编号或中文名，如 01 或 薄雾）")


def _lex_from_ns(ns):
    """从命令行命名空间取词库开关；没开就返回 None。"""
    on = bool(getattr(ns, "lexicon", False))
    picks = {k: getattr(ns, k, None) for k in ("shot", "light", "detail")}
    if not on and not any(picks.values()):
        return None
    return picks


def load_lexicon() -> dict:
    for cand in (SKILL_DIR / "assets" / LEXICON_FILE, BASE_DIR / LEXICON_FILE):
        if cand.exists():
            return json.loads(cand.read_text(encoding="utf-8"))
    return {}


def _pick(pool: list, spec, idx: int):
    """按编号 / 中文名 / 英文片段选一条；没给就按段号轮转。"""
    if not pool:
        return None
    if spec not in (None, ""):
        want = str(spec).strip().lower()
        for it in pool:
            if want == str(it.get("id", "")).lower() or want == str(it.get("zh", "")).lower():
                return it
        for it in pool:
            if want and want in str(it.get("en", "")).lower():
                return it
    return pool[idx % len(pool)]


def compose_prompt_lexicon(perf: str, shot: dict, light: dict, detail) -> str:
    """词库组合：身份锚点 + 机位 + 表演 + 光影 + 环境细节 + 一致性 + 口型锁 + 负面约束。"""
    parts = [PROMPT_HEAD, _cap(shot["en"]) + "."]
    if perf:
        parts.append(_cap(perf) + ".")
    parts.append(_cap(light["en"]) + ".")
    if detail:
        parts.append(_cap(detail["en"]) + ".")
    parts += [PROMPT_KEEP, PROMPT_LOCK, PROMPT_NEG]
    return " ".join(parts)


def auto_prompts(segs: list, keep_existing: bool = True,
                 lang: str = "en", style: str = "auto", lex=None) -> int:
    """给每段写提示词（一键模式的默认演出编排）。返回填充条数。

    lang  : en（默认，与工作流同一套英文语感）/ zh（中文四要素）
    style : auto（每段换景别/光位，MV 感）/ fixed（全片照抄工作流那条固定英文句）
    lex   : 给了就用三套词表组合（shots / lights / details），可含 shot/light/detail 锁定项
    """
    filled = 0
    total = len(segs)
    lexdb = load_lexicon() if lex is not None else {}
    if lex is not None and not lexdb:
        print("[警告] 找不到 assets/lexicon.json，回退到内置镜头库")
        lex = None
    for i, seg in enumerate(segs):
        if keep_existing and (seg.get("prompt") or "").strip():
            continue
        if style == "fixed":
            seg["prompt"] = PROMPT_FIXED
            seg["prompt_source"] = "fixed"
            filled += 1
            continue
        last = (i == total - 1) and total > 1
        if lex:
            shot = _pick(lexdb.get("shots", []), lex.get("shot"), i)
            light = _pick(lexdb.get("lights", []), lex.get("light"), i)
            detail = _pick(lexdb.get("details", []), lex.get("detail"), i // 3)
            base = SHOT_LAST_EN if last else SHOT_LIBRARY_EN[i % len(SHOT_LIBRARY_EN)]
            seg["prompt"] = compose_prompt_lexicon(base["perf"], shot, light, detail)
            seg["prompt_source"] = "lexicon:%s/%s/%s" % (
                shot["id"], light["id"], detail["id"] if detail else "-")
            filled += 1
            continue
        if lang == "zh":
            shot, act, light, env = SHOT_LIBRARY_ZH[i % len(SHOT_LIBRARY_ZH)]
            if last:
                shot = "中近景，机位固定，镜头缓慢后拉收尾"
                act = "唱完最后一句，尾音拉长，缓缓回望镜头，然后微微低头定格"
                light = "主光从顶侧一点点暗下去，只留轮廓的一线微光"
                env = "环境退到暗部，画面最后停住"
            text = compose_prompt_zh((shot, act, light, env))
        else:
            spec = SHOT_LAST_EN if last else SHOT_LIBRARY_EN[i % len(SHOT_LIBRARY_EN)]
            text = compose_prompt_en(spec)
        seg["prompt"] = text
        seg["prompt_source"] = "library-" + lang
        filled += 1
    return filled


def _find(tpl: dict, *class_types: str):
    """按 class_type 找节点 id（一套代码兼容 TaoMate 流与 SelfLift 流）。"""
    for ct in class_types:
        for k, v in tpl.items():
            if isinstance(v, dict) and v.get("class_type") == ct:
                return k
    return None


def flow_defaults(tpl: dict) -> dict:
    """按模板里的采样器决定默认步数/低分比例，避免换流后参数不匹配。"""
    if _find(tpl, "SelfLiftAvatarH3Sampler"):
        return dict(steps=8, low_scale=0.5, transition_step=5, megapixels=1.2)
    return dict(steps=3, low_scale=0.625, transition_step=5, megapixels=1.0)


def build_workflow(tpl: dict, seg: dict, proj: dict, ref_name: str,
                   song_name: str, prefix: str) -> dict:
    """按模板实际结构填值。兼容三种流：
    - TaoMate（TaoMateHDProgressiveSampler + SaveVideo）
    - SelfLift（SelfLiftAvatarH3Sampler + BasicScheduler + VHS_VideoCombine）
    - H3 双模双采（SamplerCustomAdvanced + RandomNoise + 2×BasicScheduler + SaveVideo）
    """
    w = deepcopy(tpl)
    prompt_text = (seg.get("prompt") or proj.get("default_prompt") or PROMPT_FIXED)

    # 条件 / 提示词：widget 直接写；连线则写到上游的字符串节点
    cond = _find(w, "MiniMaxH3ReferenceToVideo")
    if cond:
        pv = w[cond]["inputs"].get("prompt")
        if isinstance(pv, list):
            src = w.get(str(pv[0]))
            if isinstance(src, dict) and isinstance(src.get("inputs", {}).get("value"), str):
                src["inputs"]["value"] = prompt_text
        else:
            w[cond]["inputs"]["prompt"] = prompt_text
        w[cond]["inputs"]["ref_image_size"] = proj.get("ref_image_size", "max")

    # 参考图：模板里可能有多个 LoadImage（双参考），全部写同一张
    for _k, v in list(w.items()):
        if isinstance(v, dict) and v.get("class_type") == "LoadImage":
            v["inputs"]["image"] = ref_name

    aud = _find(w, "LoadAudio")
    if aud:
        w[aud]["inputs"]["audio"] = song_name

    # 本段音频窗
    trim = _find(w, "TrimAudioDuration")
    if trim:
        w[trim]["inputs"]["start_index"] = seg["audio_start"]
        dur = w[trim]["inputs"].get("duration")
        if isinstance(dur, list):                    # duration 由 PrimitiveFloat 驱动
            src = w.get(str(dur[0]))
            if isinstance(src, dict) and src.get("class_type") == "PrimitiveFloat":
                src["inputs"]["value"] = seg["audio_dur"]
        else:
            w[trim]["inputs"]["duration"] = seg["audio_dur"]

    # 秒 → 帧（17n+5）：ComfyMathExpression 引用的那个 PrimitiveFloat
    switch = _find(w, "ComfyMathExpression")
    if switch:
        for _k, val in w[switch]["inputs"].items():
            if isinstance(val, list) and len(val) == 2:
                src = w.get(str(val[0]))
                if isinstance(src, dict) and src.get("class_type") == "PrimitiveFloat":
                    src["inputs"]["value"] = seg["audio_dur"]
                    break

    # 采样参数
    seed = int(seg.get("seed") or proj.get("base_seed", 666))
    steps = int(proj.get("steps") or 0)
    tao = _find(w, "TaoMateHDProgressiveSampler")
    if tao:
        w[tao]["inputs"]["seed"] = seed
        w[tao]["inputs"]["steps"] = steps or 3
        w[tao]["inputs"]["cfg"] = float(proj.get("cfg", 1.0))
        if "low_scale" in w[tao]["inputs"]:
            w[tao]["inputs"]["low_scale"] = float(proj.get("low_scale", 0.625))
    sl = _find(w, "SelfLiftAvatarH3Sampler")
    if sl:
        w[sl]["inputs"]["seed"] = seed
        w[sl]["inputs"]["cfg"] = float(proj.get("cfg", 1.0))
        if "lowres_scale" in w[sl]["inputs"]:
            w[sl]["inputs"]["lowres_scale"] = float(proj.get("low_scale", 0.5))
        if "transition_step" in w[sl]["inputs"]:
            w[sl]["inputs"]["transition_step"] = int(proj.get("transition_step", 5))
    rn = _find(w, "RandomNoise")
    if rn:
        w[rn]["inputs"]["noise_seed"] = seed
    # 所有调度器统一步数（SelfLift / 双模双采都有 BasicScheduler，可能两个）
    if steps:
        for _k, v in list(w.items()):
            if isinstance(v, dict) and v.get("class_type") == "BasicScheduler":
                v["inputs"]["steps"] = steps

    res = _find(w, "ResolutionSelector")
    if res:
        w[res]["inputs"]["aspect_ratio"] = proj.get("aspect_ratio", ASPECT_DEFAULT)
        w[res]["inputs"]["megapixels"] = proj.get("megapixels", MP_DEFAULT)

    # 保存节点（VHS / SaveVideo） + 清理节点（VRAM_Debug；没有就保留原流自己的清理）
    save = _find(w, "VHS_VideoCombine", "SaveVideo")
    dbg = _find(w, "VRAM_Debug")
    if save:
        w[save]["inputs"]["filename_prefix"] = f"{prefix}/seg{seg['idx']:02d}"
        if "frame_rate" in w[save]["inputs"]:
            w[save]["inputs"]["frame_rate"] = float(TARGET_FPS)
        field = "images" if w[save]["class_type"] == "VHS_VideoCombine" else "video"
        mode = str(proj.get("cleanup", "full")).lower()
        if dbg:
            upstream = w[dbg]["inputs"].get("any_input")
            if mode in ("off", "none", "false", "0"):
                w.pop(dbg, None)
                if upstream:
                    w[save]["inputs"][field] = upstream
            else:
                w[dbg]["inputs"]["empty_cache"] = True
                w[dbg]["inputs"]["gc_collect"] = True
                w[dbg]["inputs"]["unload_all_models"] = mode != "soft"
    return w


def load_template(proj: dict, name: str | None = None) -> dict:
    fname = name or proj.get("template_file") or DEFAULT_TEMPLATE
    for cand in (SKILL_DIR / "assets" / fname, BASE_DIR / fname):
        if cand.exists():
            return json.loads(cand.read_text(encoding="utf-8"))
    raise FileNotFoundError(f"找不到模板 {fname}（应在 assets/ 下）")


# ---------------------------------------------------------------- 提示词：qwen 模式
def check_node(url: str, name: str) -> bool:
    code = http_get_status(f"{url.rstrip('/')}/object_info/{name}", timeout=25)
    return code == 200


def qwen_prompt(url: str, tpl: dict, image_name: str, intent: str,
                timeout: float = 900.0) -> str:
    """用工作流自带的 Qwen 视觉模型看图，写一条 H3 提示词。"""
    w = deepcopy(tpl)
    w[Q_IMG]["inputs"]["image"] = image_name
    w[Q_INFER]["inputs"]["提示词"] = intent
    pid = submit(url, w)
    entry, status = wait_prompt(url, pid, timeout, interval=4.0)
    if not entry or status != "success":
        msg = ""
        if entry:
            errs = [m for m in entry.get("messages", []) if m and m[0] == "execution_error"]
            msg = str(errs[:1])[:500]
        raise RuntimeError(f"Qwen 提示词生成失败（{status}）{msg}")
    out = (entry.get("outputs") or {}).get(Q_PREVIEW, {}) or {}
    texts = out.get("text") or []
    if not texts:
        raise RuntimeError("Qwen 有输出但没有文本（PreviewAny 节点未回传）")
    return str(texts[0]).strip()


def qwen_intent(seg: dict, total: int) -> str:
    spec = SHOT_LIBRARY_EN[(seg["idx"] - 1) % len(SHOT_LIBRARY_EN)]
    tail = " This is the final segment, so end on a held, closing beat." if seg["idx"] == total else ""
    return (
        "Write ONE English prompt for a MiniMax H3 Ref2VA digital-human music-video segment "
        f"(segment {seg['idx']} of {total}, exactly 10 seconds). "
        "Keep the same structure and tone as this reference prompt: "
        f"\"{PROMPT_HEAD} ... {PROMPT_LOCK} {PROMPT_NEG}\". "
        "Describe this segment as: "
        f"{spec['shot']} {spec['perf']}, {spec['light']}, {spec['env']}. {spec['camera']}{tail} "
        "Rules: keep the same person, hairstyle, clothing and background as the reference image; "
        "one continuous shot, no cuts; no second subject; no on-screen text, subtitles or overlays; "
        "do not describe mouth or lip shapes explicitly. Output only the prompt text."
    )


# ---------------------------------------------------------------- 合成
CONCAT_HEAD = "ffconcat version 1.0\n"


def normalize_segment(src: Path, dst: Path, ffmpeg: str, ss: float, tt: float) -> None:
    """把一段裁成正好 tt 秒 / 24fps / yuv420p / 无音轨，供无缝拼接。"""
    cmd = [ffmpeg, "-y", "-v", "error"]
    if ss > 0.001:
        cmd += ["-ss", f"{ss:.3f}"]
    cmd += ["-i", str(src), "-t", f"{tt:.3f}", "-an",
            "-vf", f"fps={TARGET_FPS},scale=trunc(iw/2)*2:trunc(ih/2)*2,format=yuv420p",
            "-c:v", "libx264", "-preset", "medium", "-crf", "16",
            "-movflags", "+faststart", str(dst)]
    run(cmd)


def ensure_padded_audio(proj: dict, root: Path, ffmpeg: str, ffprobe: str) -> Path:
    """尾段窗口超出歌曲末尾时，用 ffmpeg 把歌曲补静音到「所有段长之和」。

    为什么要补：H3 是 AV 联合生成，音频 latent 必须覆盖整段视频长度。
    歌曲比「段长之和」短时（末段必然如此），直接喂原曲会让最后一段的音频
    短于视频、口型/时长都不对。补静音后每段（含末段）都有满长度音频，
    多出来的那份在合成阶段被裁掉（见 plan_segments 的 out_t）。
    """
    song = Path(proj.get("vocal_audio") or proj["song"])
    need = sum(float(s["video_sec"]) for s in proj["segments"])
    try:
        have = probe_duration(ffprobe, song)
    except Exception:
        return song
    if need <= have + 0.01:
        return song
    out = root / f"{song.stem}__pad_to_{need:.3f}s.wav"
    try:
        if out.exists() and probe_duration(ffprobe, out) >= need - 0.01:
            return out
    except Exception:
        pass
    run([ffmpeg, "-y", "-v", "error", "-i", str(song),
         "-af", f"apad=whole_dur={need:.3f}", "-t", f"{need:.3f}",
         "-c:a", "pcm_s16le", str(out)])
    return out


def assemble(proj: dict, out_root: Path, ffmpeg: str, ffprobe: str,
             subtitles: str = "") -> Path:
    seg_dir = out_root / "segments"
    norm_dir = out_root / "norm"
    norm_dir.mkdir(parents=True, exist_ok=True)
    lines = [CONCAT_HEAD]
    for seg in proj["segments"]:
        src = seg_dir / f"seg{seg['idx']:02d}.mp4"
        if not src.exists():
            raise FileNotFoundError(f"缺分段：{src}")
        dst = norm_dir / f"seg{seg['idx']:02d}.mp4"
        ss = float(seg.get("out_ss") or 0.0)
        tt = float(seg.get("out_t") or seg["audio_dur"])
        normalize_segment(src, dst, ffmpeg, ss, tt)
        lines.append(f"file '{dst.as_posix()}'\n")
    list_file = out_root / "concat.txt"
    list_file.write_text("".join(lines), encoding="utf-8")

    silent = out_root / "silent.mp4"
    run([ffmpeg, "-y", "-v", "error", "-f", "concat", "-safe", "0",
         "-i", str(list_file), "-c", "copy", str(silent)])

    name = proj.get("name") or "mv"
    final = out_root / f"{name}.mp4"
    audio_src = Path(proj.get("mix_audio") or proj["song"])
    print(f"[音轨] {audio_src.name}")
    cmd = [ffmpeg, "-y", "-v", "error", "-i", str(silent),
           "-i", str(audio_src), "-map", "0:v:0", "-map", "1:a:0"]
    if subtitles:
        cmd += ["-vf", f"subtitles='{subtitles}'", "-c:v", "libx264",
                "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p"]
    else:
        cmd += ["-c:v", "copy"]
    cmd += ["-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(final)]
    run(cmd)
    return final


def verify_frames(proj: dict, root: Path, ffprobe: str, final: Path | None = None) -> tuple:
    """逐段校验：渲染帧都是 17n+5；成片帧数 == out_frames（末段可少于渲染帧）。"""
    ok = True
    lines = []
    total_expect = 0
    for seg in proj["segments"]:
        idx = seg["idx"]
        render_frames = int(seg.get("frames") or frames_for(SEG_SECONDS))
        expect = int(seg.get("out_frames") or render_frames)
        total_expect += expect
        on_grid = (render_frames % GRID_STEP == GRID_RESIDUE)   # 渲染帧必须在 17n+5 网格
        ok = ok and on_grid
        p = root / "norm" / f"seg{idx:02d}.mp4"
        if not p.exists():
            p = root / "segments" / f"seg{idx:02d}.mp4"
        got = probe_video_frames(ffprobe, p) if p.exists() else None
        good = (got == expect)
        ok = ok and good
        trim = "" if expect == render_frames else f"  裁尾 {render_frames - expect} 帧（补静音部分）"
        lines.append(f"  第{idx:02d}段 渲染 {render_frames} 帧（17×{render_frames // GRID_STEP}"
                     f"+{render_frames % GRID_STEP}）→ 成片期望 {expect} 帧 / 实际 {got} 帧 "
                     f"{'OK' if good else '偏差'}{'' if on_grid else '  ⚠ 渲染帧不在 17n+5 网格'}{trim}")
    if final and final.exists():
        got = probe_video_frames(ffprobe, final)
        exp_final = total_expect
        song = Path(proj.get("song") or "")
        if song.exists():
            try:
                exp_final = int(round(min(total_expect / TARGET_FPS,
                                          probe_duration(ffprobe, song)) * TARGET_FPS))
            except Exception:
                pass
        good = got is not None and abs(got - exp_final) <= 1
        ok = ok and good
        lines.append(f"  成片   期望 {exp_final} 帧 / 实际 {got} 帧 {'OK' if good else '偏差'}"
                     f"（段成片帧合计 {total_expect}）")
    return ok, lines


# ---------------------------------------------------------------- 子命令
def _prepare_outputs(proj: dict) -> Path:
    root = Path(proj.get("output_dir") or (Path.cwd() / "MV_out")).resolve()
    for sub in ("workflows", "raw", "segments", "norm"):
        (root / sub).mkdir(parents=True, exist_ok=True)
    return root


def do_init(ns) -> int:
    _fd = flow_defaults(load_template({"template_file": DEFAULT_TEMPLATE}))
    song = Path(ns.song).expanduser().resolve()
    image = Path(ns.image).expanduser().resolve()
    for p, what in ((song, "歌曲"), (image, "参考图")):
        if not p.exists():
            print(f"[错误] {what}不存在：{p}")
            return 2
    ffmpeg, ffprobe = which_ffmpeg(getattr(ns, "ffmpeg", "") or "")
    dur = probe_duration(ffprobe, song)
    segs = plan_segments(dur, ns.seg)
    proj = {
        "name": ns.name or song.stem.replace(" ", "_")[:40],
        "comfyui_url": getattr(ns, "url", "") or DEFAULT_URL,
        "template_file": DEFAULT_TEMPLATE,
        "song": str(song),
        "image": str(image),
        "output_dir": str(Path(ns.out).resolve()) if ns.out
        else str(Path.cwd() / f"MV_{ns.name or 'out'}"),
        "segment_seconds": ns.seg,
        "segment_frames": out_frames_for(ns.seg),
        "fps": TARGET_FPS,
        "aspect_ratio": ns.aspect or ASPECT_DEFAULT,
        "megapixels": getattr(ns, "megapixels", None) or _fd["megapixels"],
        "ref_image_size": ns.ref_size,
        "steps": getattr(ns, "steps", None) or _fd["steps"],
        "cfg": 1.0,
        "low_scale": getattr(ns, "low_scale", None) or _fd["low_scale"],
        "transition_step": getattr(ns, "transition_step", None) or _fd["transition_step"],
        "base_seed": ns.seed,
        "cleanup": ns.cleanup,
        "ffmpeg": getattr(ns, "ffmpeg", "") or "",
        "subtitles": "",
        "prompt_lang": getattr(ns, "prompt_lang", None) or "en",
        "prompt_style": getattr(ns, "prompt_style", None) or "auto",
        "lexicon": _lex_from_ns(ns),
        "default_prompt": PROMPT_FIXED,
        "segments": segs,
    }
    if getattr(ns, "lyrics", "") and Path(ns.lyrics).exists():
        raw = [l.strip() for l in Path(ns.lyrics).read_text(encoding="utf-8").splitlines() if l.strip()]
        if raw:
            for i, seg in enumerate(segs):
                seg["lyric"] = raw[i] if i < len(raw) else raw[-1]
            print(f"[提示] 已按 --lyrics 分配歌词（{len(raw)} 行 → {len(segs)} 段）")
    for i, seg in enumerate(segs):
        seg["seed"] = int(ns.seed) + i

    if not getattr(ns, "no_auto_prompt", False):
        lang = getattr(ns, "prompt_lang", None) or "en"
        style = getattr(ns, "prompt_style", None) or "auto"
        lex = _lex_from_ns(ns)
        n = auto_prompts(segs, lang=lang, style=style, lex=lex)
        if style == "fixed":
            mode_desc = "照抄工作流固定英文句"
        elif lex:
            mode_desc = "词库组合（20 镜头词 × 21 光影 × 4 细节）"
        else:
            mode_desc = f"{lang} 镜头库（每段一镜）"
        print(f"[提示词] {mode_desc}，已写 {n} 段（可在 mv.json 里逐段改）")

    save_project(Path(ns.project).resolve(), proj)

    tf = frames_for(ns.seg)
    print(f"歌曲   {song.name}  {dur:.2f}s")
    print(f"参考图 {image.name}")
    print(f"切段   每段目标 {ns.seg:g}s → 吸附到 {tf} 帧"
          f"（17×{tf // 17}+{tf % 17}）= {tf / TARGET_FPS:.3f}s；共 {len(segs)} 段")
    print("规则   每段帧数都是 17n+5；段长 = 帧数/24；成片不做裁剪（尾部超出歌曲的部分由 -shortest 截掉）")
    print(f"输出   {proj['output_dir']}")
    print("")
    print(" idx   音频窗       段长       帧数(17n+5)     成片帧")
    for s in segs:
        mark = "" if s["frames"] % GRID_STEP == GRID_RESIDUE else "  ⚠ 不在网格"
        print(f" {s['idx']:>3}  {s['audio_start']:>8.3f}s  {s['audio_dur']:>7.3f}s  "
              f"{s['frames']:>7} (17×{s['frames'] // GRID_STEP}+{s['frames'] % GRID_STEP})"
              f"  {s['out_frames']:>6}{mark}")
    pad_segs = [s for s in segs if float(s.get("padded") or 0) > 0]
    if pad_segs:
        p = pad_segs[-1]
        print("")
        print(f"尾段处理：第 {p['idx']} 段窗口比歌曲末尾多 {p['padded']:.3f}s → "
              f"渲染时该段音频末尾补静音（补满 {p['frames']} 帧），")
        print(f"          合成时把多出的 {p['frames'] - p['out_frames']} 帧裁掉，"
              f"成片该段 {p['out_frames']} 帧。")
    print("")
    print(f"项目已写出：{Path(ns.project).resolve()}")
    return 0


def cmd_separate(args) -> int:
    """人声分离：渲染用干净人声驱动口型，成片音轨用人声+伴奏合并。"""
    here = str(Path(__file__).resolve().parent)
    if here not in sys.path:          # 直接用脚本目录，避免 -P/PYTHONSAFEPATH 下找不到
        sys.path.insert(0, here)
    import mv_audio                  # 同目录的配套脚本
    proj_path = Path(args.project)
    proj = load_project(proj_path)
    url = args.url or proj["comfyui_url"]
    root = _prepare_outputs(proj)

    res = mv_audio.do_separate(
        url, Path(proj["song"]), root,
        chunk_length=args.chunk_length, chunk_overlap=args.chunk_overlap,
        fade=args.fade, timeout=args.timeout,
        ffmpeg_bin=proj.get("ffmpeg") or "",
        also_mix=not args.no_mix,
        vocal_gain=args.vocal_gain, inst_gain=args.inst_gain)

    proj["vocal_audio"] = res["vocals"]
    proj["inst_audio"] = res["inst"]
    if res.get("mix"):
        proj["mix_audio"] = res["mix"]
    proj["separated"] = True
    save_project(proj_path, proj)

    print("")
    print("[已写回项目]")
    print(f"  渲染驱动音频  vocal_audio = {Path(res['vocals']).name}")
    print(f"  成片音轨      mix_audio   = {Path(proj.get('mix_audio') or proj['song']).name}")
    if not proj.get("mix_audio"):
        print("  （无 mix_audio，成片直接用原曲；不想合并就加 --no-mix）")
    print(f"下一步：python -u mv_build.py run --project {proj_path.name}"
          "   （先 --only 1 试一段）")
    return 0


def do_run(ns) -> int:
    proj_path = Path(ns.project)
    proj = load_project(proj_path)
    url = getattr(ns, "url", "") or proj["comfyui_url"]
    tpl = load_template(proj)
    root = _prepare_outputs(proj)
    ffmpeg, ffprobe = which_ffmpeg(proj.get("ffmpeg") or getattr(ns, "ffmpeg", "") or "")

    if getattr(ns, "dry_run", False):
        print("--dry-run：不联系 ComfyUI，只建工作流。")
    else:
        try:
            st = check_server(url)
        except Exception as e:
            print(f"[错误] 连不上 ComfyUI {url}：{e}")
            print("  先启动 ComfyUI（或改 mv.json 的 comfyui_url）；体检："
                  "python -u mv_build.py doctor")
            return 2
        dev = (st.get("devices") or [{}])[0]
        print(f"ComfyUI {url}  OK  {dev.get('name', '?')}  "
              f"空闲VRAM {dev.get('vram_free', 0) / 2**30:.1f}GB")

    only = None
    if ns.only:
        only = set()
        for part in str(ns.only).split(","):
            part = part.strip()
            if "-" in part:
                a, b = part.split("-", 1)
                only.update(range(int(a), int(b) + 1))
            elif part:
                only.add(int(part))

    targets = [s for s in proj["segments"] if not only or s["idx"] in only]
    if not targets:
        print("[错误] 没有匹配的段号")
        return 2

    if getattr(ns, "dry_run", False):
        ref_name = Path(proj["image"]).name
        song_name = Path(proj["song"]).name
        print("--dry-run：不上传资产（工作流里用文件名占位）。")
    else:
        song_file = ensure_padded_audio(proj, root, ffmpeg, ffprobe)
        if song_file.name != Path(proj["song"]).name:
            pad = sum(float(s.get("padded") or 0) for s in proj["segments"])
            proj["render_audio"] = str(song_file)
            print(f"[音频] 末段窗口超出歌曲 {pad:.3f}s → 末尾补静音：{song_file.name}")
            print("        （这段静音只用于渲染对齐，合成时会被裁掉）")
        print(f"上传资产 …（{Path(proj['image']).name} / {song_file.name}）")
        ref_name = upload_asset(url, Path(proj["image"]))
        song_name = upload_asset(url, song_file)
        print(f"  input: {ref_name} | {song_name}")

    prefix = f"MV/{proj['name']}"
    manifest_path = root / "manifest.json"

    def flush():
        proj["_manifest"] = str(manifest_path)
        save_project(proj_path, proj)
        manifest_path.write_text(json.dumps(proj, ensure_ascii=False, indent=2), encoding="utf-8")

    todo = []
    wf_by_idx = {}
    for seg in targets:
        seg_out = root / "segments" / f"seg{seg['idx']:02d}.mp4"
        if getattr(ns, "skip_existing", True) and seg_out.exists() and seg.get("status") == "done":
            print(f"[跳过] 第{seg['idx']}段 已存在 {seg_out.name}")
            continue
        wf = build_workflow(tpl, seg, proj, ref_name, song_name, prefix)
        (root / "workflows" / f"seg{seg['idx']:02d}.json").write_text(
            json.dumps(wf, ensure_ascii=False, indent=2), encoding="utf-8")
        seg["status"] = "built"
        wf_by_idx[seg["idx"]] = wf
        todo.append((seg, wf))
    flush()

    if getattr(ns, "dry_run", False):
        print(f"已建 {len(todo)} 段工作流，--dry-run 不入队。")
        return 0

    for seg, wf in todo:
        pid = submit(url, wf)
        seg["prompt_id"] = pid
        seg["status"] = "queued"
        seg["queued_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
        seg["queued_ts"] = time.time()
        print(f"[入队] 第{seg['idx']:02d}段 prompt_id={pid}  "
              f"({seg['frames']}帧 → 出片 {seg.get('out_frames')}帧 / {seg['out_t']}s)")
        flush()

    deadline = time.time() + ns.timeout
    target_idx = {s["idx"] for s in targets}
    pending = [s for s in proj["segments"]
               if s.get("status") in ("queued", "running") and s["idx"] in target_idx]
    while pending and time.time() < deadline:
        for seg in list(pending):
            pid = seg.get("prompt_id")
            if not pid:
                pending.remove(seg)
                continue
            entry = history(url, pid)
            if not entry:
                # 防止 prompt 被 ComfyUI 静默丢弃后空等：连续 3 次既不在队列也无历史 → 重投
                try:
                    q = http_json(url.rstrip("/") + "/queue", timeout=20)
                    ids = [i[1] for i in (q.get("queue_running") or [])] + \
                          [i[1] for i in (q.get("queue_pending") or [])]
                except Exception:
                    ids = None
                if ids is not None and pid not in ids:
                    seg["_lost"] = int(seg.get("_lost", 0)) + 1
                    if seg["_lost"] >= 3:
                        wf = wf_by_idx.get(seg["idx"])
                        if wf:
                            try:
                                new_pid = submit(url, deepcopy(wf))
                                print(f"[重投] 第{seg['idx']:02d}段 prompt 丢失（不在队列/历史），"
                                      f"已重新提交 {new_pid}")
                                seg["prompt_id"] = new_pid
                                seg["_lost"] = 0
                                seg["queued_ts"] = time.time()
                                flush()
                            except Exception as e:
                                print(f"[重投失败] 第{seg['idx']:02d}段 {e}")
                        else:
                            seg["_lost"] = 0
                continue
            status = ((entry.get("status") or {}).get("status_str") or "?").lower()
            if status == "success":
                item = first_output(entry)
                if not item:
                    seg["status"] = "failed"
                    seg["error"] = "无输出（SaveVideo 未产出文件）"
                    print(f"[失败] 第{seg['idx']:02d}段 无输出")
                else:
                    raw = download_view(url, item, root / "raw" / f"seg{seg['idx']:02d}.mp4")
                    shutil.copy2(raw, root / "segments" / f"seg{seg['idx']:02d}.mp4")
                    seg["status"] = "done"
                    seg["raw_file"] = item["filename"]
                    seg["elapsed"] = round(time.time() - float(seg.get("queued_ts") or time.time()), 1)
                    vram = ((entry.get("outputs") or {}).get(N_CLEANUP, {}) or {}).get("text") or []
                    if vram:
                        seg["vram"] = vram[0]
                    print(f"[完成] 第{seg['idx']:02d}段 → {raw.name} "
                          f"({seg['elapsed']}s 含排队, {item['filename']})"
                          + (f"  显存 {vram[0]} (前x后)" if vram else ""))
                pending.remove(seg)
                flush()
            elif status in ("error", "failed"):
                msg = [m for m in entry.get("messages", []) if m and m[0] == "execution_error"]
                seg["status"] = "failed"
                seg["error"] = str(msg[:1])[:600]
                print(f"[失败] 第{seg['idx']:02d}段 {seg['error'][:300]}")
                pending.remove(seg)
                flush()
            elif seg.get("status") != "running":
                seg["status"] = "running"
                flush()
        if pending:
            time.sleep(ns.interval)

    ok = [s for s in proj["segments"] if s.get("status") == "done"]
    bad = [s for s in proj["segments"] if s.get("status") == "failed"]
    print(f"\n渲染结果：完成 {len(ok)}/{len(proj['segments'])} 段"
          + (f"，失败 {[s['idx'] for s in bad]}" if bad else ""))

    if getattr(ns, "no_assemble", False):
        print("--no-assemble：跳过合成。")
        return 0

    missing = [s["idx"] for s in proj["segments"]
               if not (root / "segments" / f"seg{s['idx']:02d}.mp4").exists()]
    if missing:
        print(f"[未合成] 第 {missing} 段还缺片；补跑："
              f"python -u mv_build.py run --project {proj_path.name} --only "
              f"{','.join(map(str, missing))}")
        return 1

    try:
        final = assemble(proj, root, ffmpeg, ffprobe, proj.get("subtitles") or "")
    except Exception as e:
        print(f"[合成失败] {e}")
        return 1
    info = probe_json(ffprobe, final)
    dur = float((info.get("format") or {}).get("duration") or 0)
    kinds = sorted({s.get("codec_type") for s in info.get("streams", [])})
    print(f"\n成片：{final}  {dur:.2f}s  流={kinds}")
    if not getattr(ns, "no_verify", False):
        good, lines = verify_frames(proj, root, ffprobe, final)
        print("帧数校验（每段 10s = 240 帧）：" + ("通过" if good else "有偏差"))
        for l in lines:
            print(l)
    print(f"分段目录：{root / 'segments'}   清单：{manifest_path}")
    return 0


def cmd_init(args) -> int:
    return do_init(args)


def cmd_run(args) -> int:
    if getattr(args, "redo", False):
        args.skip_existing = False
    return do_run(args)


def cmd_prompts(args) -> int:
    proj_path = Path(args.project)
    proj = load_project(proj_path)
    url = args.url or proj["comfyui_url"]
    segs = proj["segments"]
    total = len(segs)

    if args.mode == "auto":
        lang = args.prompt_lang or proj.get("prompt_lang") or "en"
        style = args.prompt_style or proj.get("prompt_style") or "auto"
        lex = _lex_from_ns(args) or (proj.get("lexicon") or None)
        n = auto_prompts(segs, keep_existing=not args.force, lang=lang, style=style, lex=lex)
        proj["prompt_lang"], proj["prompt_style"] = lang, style
        if lex:
            proj["lexicon"] = lex
        save_project(proj_path, proj)
        print(f"镜头库写入 {n} 段（共 {total} 段，lang={lang} style={style}）→ {proj_path}")
        return 0

    # qwen 模式：用工作流自带的 Qwen 视觉模型看图写提示词
    tpl = load_template(proj, QWEN_TEMPLATE)
    try:
        st = check_server(url)
    except Exception as e:
        print(f"[错误] 连不上 ComfyUI {url}：{e}（qwen 模式需要线上；离线用 --mode auto）")
        return 2
    dev = (st.get("devices") or [{}])[0]
    print(f"ComfyUI {url} OK  空闲VRAM {dev.get('vram_free', 0) / 2**30:.1f}GB")
    if not check_node(url, "QwenTE_ImageInfer"):
        print("[错误] 服务器上没有 QwenTE_ImageInfer（comfyUI-llama-TE 未装），"
              "改用 --mode auto。")
        return 2
    ref_name = upload_asset(url, Path(proj["image"]))
    print(f"参考图 input: {ref_name}")

    targets = [s for s in segs if args.force or not (s.get("prompt") or "").strip()]
    if args.only:
        keep = set()
        for part in str(args.only).split(","):
            part = part.strip()
            if "-" in part:
                a, b = part.split("-", 1)
                keep.update(range(int(a), int(b) + 1))
            elif part:
                keep.add(int(part))
        targets = [s for s in targets if s["idx"] in keep]
    if not targets:
        print("没有需要写提示词的段（加 --force 覆盖已有）。")
        return 0

    for seg in targets:
        intent = qwen_intent(seg, total)
        try:
            txt = qwen_prompt(url, tpl, ref_name, intent, timeout=args.timeout_per)
        except Exception as e:
            print(f"[回退] 第{seg['idx']:02d}段 qwen 失败（{e}），用镜头库补")
            auto_prompts([seg], keep_existing=False,
                         lang=args.prompt_lang or proj.get("prompt_lang") or "en",
                         style=args.prompt_style or proj.get("prompt_style") or "auto")
        else:
            seg["prompt"] = txt
            seg["prompt_source"] = "qwen"
        seg["status"] = "new"
        print(f"[第{seg['idx']:02d}段] {(seg.get('prompt') or '')[:90]}…")
        save_project(proj_path, proj)
    print(f"已写入 {len(targets)} 段提示词 → {proj_path}")
    return 0


def cmd_build(args) -> int:
    proj = load_project(Path(args.project))
    tpl = load_template(proj)
    root = _prepare_outputs(proj)
    ref_name = Path(proj["image"]).name
    song_path = Path(proj["song"])
    ffmpeg, ffprobe = which_ffmpeg(proj.get("ffmpeg") or "")
    try:
        song_path = ensure_padded_audio(proj, root, ffmpeg, ffprobe)
    except Exception as e:
        print(f"[警告] 补静音失败（{e}），工作流里先用原曲名")
    song_name = song_path.name
    prefix = f"MV/{proj['name']}"
    for seg in proj["segments"]:
        wf = build_workflow(tpl, seg, proj, ref_name, song_name, prefix)
        out = root / "workflows" / f"seg{seg['idx']:02d}.json"
        out.write_text(json.dumps(wf, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[工作流] {out.name}  渲染 {seg['frames']}帧 → 出片 {seg.get('out_frames')}帧 "
              f"prompt={(seg.get('prompt') or '(空)')[:40]}")
    print(f"共 {len(proj['segments'])} 段，未提交。")
    return 0


def cmd_assemble(args) -> int:
    proj = load_project(Path(args.project))
    root = _prepare_outputs(proj)
    ffmpeg, ffprobe = which_ffmpeg(proj.get("ffmpeg") or args.ffmpeg)
    final = assemble(proj, root, ffmpeg, ffprobe, args.subtitles or proj.get("subtitles") or "")
    info = probe_json(ffprobe, final)
    dur = float((info.get("format") or {}).get("duration") or 0)
    print(f"成片：{final}  {dur:.2f}s")
    if not args.no_verify:
        good, lines = verify_frames(proj, root, ffprobe, final)
        print("帧数校验：" + ("通过" if good else "有偏差"))
        for l in lines:
            print(l)
    return 0


def cmd_verify(args) -> int:
    proj = load_project(Path(args.project))
    root = _prepare_outputs(proj)
    _ffmpeg, ffprobe = which_ffmpeg(proj.get("ffmpeg") or args.ffmpeg)
    final = root / f"{proj.get('name') or 'mv'}.mp4"
    good, lines = verify_frames(proj, root, ffprobe, final if final.exists() else None)
    print("帧数校验（每段 10s = 240 帧）：" + ("通过" if good else "有偏差"))
    for l in lines:
        print(l)
    return 0 if good else 1


def cmd_status(args) -> int:
    proj = load_project(Path(args.project))
    url = args.url or proj["comfyui_url"]
    try:
        q = http_json(url.rstrip("/") + "/queue", timeout=30)
        running = [i[1] for i in (q.get("queue_running") or [])]
        pend = [i[1] for i in (q.get("queue_pending") or [])]
        print(f"队列：运行 {len(running)} / 等待 {len(pend)}")
    except Exception as e:
        print(f"[警告] 读队列失败：{e}")
    for seg in proj["segments"]:
        pid = seg.get("prompt_id") or "-"
        print(f" 第{seg['idx']:02d}段 状态={seg.get('status', 'new'):<8} "
              f"渲染={seg.get('frames')}帧 出片={seg.get('out_frames')}帧 "
              f"prompt_id={pid}")
    return 0


def cmd_doctor(args) -> int:
    proj = load_project(Path(args.project)) if args.project and Path(args.project).exists() else None
    url = args.url or (proj or {}).get("comfyui_url") or DEFAULT_URL
    ok = True
    print("== 1. ComfyUI ==")
    try:
        st = check_server(url)
        dev = (st.get("devices") or [{}])[0]
        sysinfo = st.get("system") or {}
        print(f"  OK {url}  ComfyUI {sysinfo.get('comfyui_version', '?')}  "
              f"Python {sysinfo.get('python_version', '?').split()[0]}")
        print(f"  GPU {dev.get('name', '?')}  空闲 {dev.get('vram_free', 0) / 2**30:.1f}GB / "
              f"总 {dev.get('vram_total', 0) / 2**30:.1f}GB")
    except Exception as e:
        print(f"  [X] 连不上 {url}：{e}")
        ok = False

    print("== 2. 节点 ==")
    if ok:
        miss = [n for n in CORE_NODES if not check_node(url, n)]
        for n in OPTIONAL_NODES:
            hit = check_node(url, n)
            print(f"  {'OK ' if hit else '-- '} {n}"
                  + ("" if hit else "（可选，缺了按文档降级）"))
        if miss:
            ok = False
            print(f"  [X] 缺核心节点：{miss}")
        else:
            print("  OK 核心节点齐全")

    print("== 3. 模型 ==")
    if ok:
        try:
            need = {
                "UNETLoader": ("unet_name", "H3\\minimax_h3_hybrid_fl2va_ref2va_b25-49-int8_r.safetensors"),
                "LoraLoaderModelOnly": ("lora_name", "H3\\dmad_minimax_h3_4step_full_critic_comfyui.safetensors"),
                "CLIPLoader": ("clip_name", "H3\\qwen3vl_32b_minimax_h3_ultra_uncensored_heretic_int8_convrot.safetensors"),
            }
            for node, (field, want) in need.items():
                info = http_json(f"{url.rstrip('/')}/object_info/{node}", timeout=30)
                spec = (info.get(node) or {}).get("input", {}).get("required", {}).get(field) or []
                choices = spec[0] if spec and isinstance(spec[0], list) else []
                hit = want in choices
                print(f"  {'OK ' if hit else '[X]'} {want}")
                if not hit:
                    ok = False
                    if choices:
                        print(f"      可选（前5）：{choices[:5]}")
            vae_info = http_json(f"{url.rstrip('/')}/object_info/VAELoader", timeout=30)
            vae_spec = (vae_info.get("VAELoader") or {}).get("input", {}).get("required", {}).get("vae_name") or []
            vae_choices = vae_spec[0] if vae_spec and isinstance(vae_spec[0], list) else []
            for want in ("minimax_h3_video_vae_int8_convrot.safetensors",
                         "minimax_h3_audio_vae_fp32.safetensors",
                         "taeh3.safetensors"):
                hit = want in vae_choices
                print(f"  {'OK ' if hit else '[X]'} {want}")
                ok = ok and hit
            # SelfLift 的高分上采样模型（自己的枚举，不在 VAELoader 列表里）
            try:
                sl = http_json(f"{url.rstrip('/')}/object_info/SelfLiftAvatarH3Sampler", timeout=30)
                spec = (sl.get("SelfLiftAvatarH3Sampler") or {}).get("input", {}).get(
                    "required", {}).get("upscaler_model") or []
                ups = spec[0] if spec and isinstance(spec[0], list) else []
                want = "minimax_h3_latent_upscaler_3d_conv_v1_bf16.safetensors"
                hit = want in ups
                print(f"  {'OK ' if hit else '[X]'} {want}（SelfLift 上采样）")
                if not hit and ups:
                    print(f"      可选：{ups[:6]}")
                ok = ok and hit
            except Exception as e:
                print(f"  [警告] 读 SelfLift 上采样清单失败：{e}")
        except Exception as e:
            print(f"  [警告] 读模型清单失败：{e}")

    print("== 4. ffmpeg ==")
    ffmpeg, ffprobe = which_ffmpeg(args.ffmpeg or ((proj or {}).get("ffmpeg") or ""))
    for p, what in ((ffmpeg, "ffmpeg"), (ffprobe, "ffprobe")):
        exists = Path(p).exists() or shutil.which(p)
        print(f"  {'OK ' if exists else '[X]'} {what}: {p}")
        ok = ok and bool(exists)

    print("== 5. 资产 ==")
    if proj:
        for key, what in (("song", "歌曲"), ("image", "参考图")):
            p = Path(proj.get(key) or "")
            hit = p.exists()
            print(f"  {'OK ' if hit else '[X]'} {what}: {p}")
            ok = ok and hit
    else:
        print("  （没给 --project，跳过）")

    print("")
    print("体检结论：" + ("可以开跑" if ok else "有阻塞项，按上面 [X] 处理（见 references/troubleshooting.md）"))
    return 0 if ok else 1


def cmd_oneshot(args) -> int:
    """一条命令：切段 → 写提示词 → 渲染 → 合成。"""
    print("=== 一键 MV：每段 10 秒 / 240 帧 ===")
    init_ns = argparse.Namespace(
        song=args.song, image=args.image, project=args.project, name=args.name,
        out=args.out, seg=args.seg, aspect=args.aspect, ref_size=args.ref_size,
        steps=args.steps, seed=args.seed, cleanup=args.cleanup, lyrics=args.lyrics,
        url=args.url, ffmpeg=args.ffmpeg, no_auto_prompt=(args.prompt_mode == "qwen"),
        prompt_lang=args.prompt_lang, prompt_style=args.prompt_style,
        lexicon=args.lexicon, shot=args.shot, light=args.light, detail=args.detail,
    )
    rc = do_init(init_ns)
    if rc != 0:
        return rc

    if getattr(args, "separate", False):
        print("\n--- 人声分离：口型用干净人声，成片音轨用人声+伴奏合并 ---")
        try:
            cmd_separate(argparse.Namespace(
                project=args.project, url=args.url, chunk_length=10.0,
                chunk_overlap=0.1, fade="linear", timeout=args.sep_timeout,
                no_mix=False, vocal_gain=0.0, inst_gain=0.0))
        except Exception as e:
            print(f"[警告] 人声分离失败（{e}）→ 继续用原曲渲染")

    if args.prompt_mode == "qwen":
        print("\n--- 用工作流自带的 Qwen 视觉模型写每段提示词 ---")
        pr_ns = argparse.Namespace(project=args.project, mode="qwen", force=False,
                                   only="", url=args.url, timeout_per=args.timeout_per)
        try:
            rc = cmd_prompts(pr_ns)
            if rc != 0:
                print("[回退] qwen 模式不可用 → 改用内置镜头库")
                proj = load_project(Path(args.project))
                auto_prompts(proj["segments"], lang=args.prompt_lang,
                             style=args.prompt_style)
                save_project(Path(args.project), proj)
        except Exception as e:
            print(f"[回退] qwen 模式异常（{e}）→ 改用内置镜头库")
            proj = load_project(Path(args.project))
            auto_prompts(proj["segments"], lang=args.prompt_lang,
                         style=args.prompt_style)
            save_project(Path(args.project), proj)

    run_ns = argparse.Namespace(
        project=args.project, only=args.only, dry_run=args.dry_run,
        no_assemble=args.no_assemble, skip_existing=not args.redo,
        url=args.url, ffmpeg=args.ffmpeg, interval=args.interval,
        timeout=args.timeout, no_verify=args.no_verify,
    )
    return do_run(run_ns)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description="一键MV（MiniMax H3 + TaoMate HD 数字人 · 每段 10 秒 = 240 帧）")
    sub = ap.add_subparsers(dest="cmd", required=True)

    # oneshot
    p = sub.add_parser("oneshot", help="一条命令出片（切段+提示词+渲染+合成）")
    p.add_argument("--song", required=True, help="歌曲 mp3/wav")
    p.add_argument("--image", required=True, help="人物定妆图 png/jpg")
    p.add_argument("--project", default="mv.json")
    p.add_argument("--name", default="")
    p.add_argument("--out", default="", help="输出目录")
    p.add_argument("--seg", type=float, default=SEG_SECONDS, help="每段秒数（默认 10）")
    p.add_argument("--aspect", default=ASPECT_DEFAULT,
                   help="画幅，如 9:16 (Portrait) / 16:9 (Widescreen) / 4:3 (Standard)")
    p.add_argument("--ref-size", default="max", choices=["max", "match"])
    p.add_argument("--steps", type=int, default=None,
                   help="总步数（不填按模板自动：TaoMate=3，SelfLift=8）")
    p.add_argument("--seed", type=int, default=666)
    p.add_argument("--cleanup", default="full", choices=["full", "soft", "off"])
    p.add_argument("--lyrics", default="", help="歌词 txt（可选，只用于分配段落主题）")
    p.add_argument("--prompt-lang", default=None, choices=["en", "zh"],
                   help="提示词语言：en=英文骨架（默认，与工作流一致）/ zh=中文四要素")
    p.add_argument("--prompt-style", default=None, choices=["auto", "fixed"],
                   help="auto=每段换景别/光位（默认）/ fixed=全片照抄工作流那条固定英文句")
    _add_lexicon_args(p)
    p.add_argument("--prompt-mode", default="auto", choices=["auto", "qwen"],
                   help="auto=内置镜头库（默认、离线可跑）；qwen=用工作流里的视觉模型看图写")
    p.add_argument("--separate", action="store_true",
                   help="先做人声分离：口型由人声驱动，成片音轨用人声+伴奏合并"
                        "（需要 AudioSeparation 节点；失败自动回退原曲）")
    p.add_argument("--sep-timeout", type=float, default=3600.0, help="人声分离超时秒数")
    p.add_argument("--only", default="", help="只跑这些段，如 1 或 2-4")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--no-assemble", action="store_true")
    p.add_argument("--redo", action="store_true", help="已完成的段也重跑")
    p.add_argument("--no-verify", action="store_true", help="跳过 240 帧校验")
    p.add_argument("--url", default="")
    p.add_argument("--ffmpeg", default="")
    p.add_argument("--interval", type=float, default=8.0)
    p.add_argument("--timeout", type=float, default=14400.0)
    p.add_argument("--timeout-per", type=float, default=900.0, help="qwen 单段超时秒数")
    p.set_defaults(func=cmd_oneshot)

    # init
    p = sub.add_parser("init", help="只切段、写 project.json")
    p.add_argument("--song", required=True)
    p.add_argument("--image", required=True)
    p.add_argument("--project", default="mv.json")
    p.add_argument("--name", default="")
    p.add_argument("--out", default="")
    p.add_argument("--seg", type=float, default=SEG_SECONDS)
    p.add_argument("--aspect", default=ASPECT_DEFAULT,
                   help="画幅（下拉原文），默认 9:16 (Portrait Widescreen)")
    p.add_argument("--ref-size", default="max", choices=["max", "match"])
    p.add_argument("--steps", type=int, default=None,
                   help="总步数（不填按模板自动：TaoMate=3，SelfLift=8）")
    p.add_argument("--seed", type=int, default=666)
    p.add_argument("--cleanup", default="full", choices=["full", "soft", "off"])
    p.add_argument("--lyrics", default="")
    p.add_argument("--prompt-lang", default=None, choices=["en", "zh"])
    p.add_argument("--prompt-style", default=None, choices=["auto", "fixed"])
    _add_lexicon_args(p)
    p.add_argument("--no-auto-prompt", action="store_true", help="不自动写提示词")
    p.add_argument("--url", default="")
    p.add_argument("--ffmpeg", default="")
    p.set_defaults(func=cmd_init)

    # separate
    p = sub.add_parser("separate", help="人声分离（渲染用人声 / 成片用合并音轨）")
    p.add_argument("--project", default="mv.json")
    p.add_argument("--url", default="")
    p.add_argument("--chunk-length", type=float, default=10.0)
    p.add_argument("--chunk-overlap", type=float, default=0.1)
    p.add_argument("--fade", default="linear",
                   choices=["linear", "half_sine", "logarithmic", "exponential"])
    p.add_argument("--timeout", type=float, default=3600.0)
    p.add_argument("--no-mix", action="store_true",
                   help="不生成 mix_audio（成片直接用原曲）")
    p.add_argument("--vocal-gain", type=float, default=0.0)
    p.add_argument("--inst-gain", type=float, default=0.0)
    p.set_defaults(func=cmd_separate)

    # prompts
    p = sub.add_parser("prompts", help="补写每段提示词")
    p.add_argument("--project", default="mv.json")
    p.add_argument("--mode", default="auto", choices=["auto", "qwen"])
    p.add_argument("--prompt-lang", default=None, choices=["en", "zh"])
    p.add_argument("--prompt-style", default=None, choices=["auto", "fixed"])
    _add_lexicon_args(p)
    p.add_argument("--force", action="store_true", help="覆盖已有提示词")
    p.add_argument("--only", default="")
    p.add_argument("--url", default="")
    p.add_argument("--timeout-per", type=float, default=900.0)
    p.set_defaults(func=cmd_prompts)

    # run
    p = sub.add_parser("run", help="渲染 + 合成整支 MV")
    p.add_argument("--project", default="mv.json")
    p.add_argument("--only", default="")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--no-assemble", action="store_true")
    p.add_argument("--skip-existing", action="store_true", default=True)
    p.add_argument("--redo", action="store_true",
                   help="已完成的段也重跑（换了音频/提示词/seed 后必须加）")
    p.add_argument("--no-verify", action="store_true")
    p.add_argument("--url", default="")
    p.add_argument("--ffmpeg", default="")
    p.add_argument("--interval", type=float, default=8.0)
    p.add_argument("--timeout", type=float, default=14400.0)
    p.set_defaults(func=cmd_run)

    # build
    p = sub.add_parser("build", help="只产出工作流 JSON")
    p.add_argument("--project", default="mv.json")
    p.set_defaults(func=cmd_build)

    # assemble
    p = sub.add_parser("assemble", help="用已有分段重新合成")
    p.add_argument("--project", default="mv.json")
    p.add_argument("--subtitles", default="")
    p.add_argument("--ffmpeg", default="")
    p.add_argument("--no-verify", action="store_true")
    p.set_defaults(func=cmd_assemble)

    # verify
    p = sub.add_parser("verify", help="校验每段 240 帧")
    p.add_argument("--project", default="mv.json")
    p.add_argument("--ffmpeg", default="")
    p.set_defaults(func=cmd_verify)

    # status
    p = sub.add_parser("status", help="查看进度")
    p.add_argument("--project", default="mv.json")
    p.add_argument("--url", default="")
    p.set_defaults(func=cmd_status)

    # doctor
    p = sub.add_parser("doctor", help="环境体检")
    p.add_argument("--project", default="")
    p.add_argument("--url", default="")
    p.add_argument("--ffmpeg", default="")
    p.set_defaults(func=cmd_doctor)

    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
