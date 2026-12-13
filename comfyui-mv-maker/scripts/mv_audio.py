#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""人声分离 + 最后合并（一键 MV 配套脚本）。

为什么需要它
------------
H3 是 AV 联合生成：视频的口型由「这段音频的 latent」驱动。整首歌混音里伴奏、鼓点、
和声都会参与条件，口型会更"钝"。把**人声**单独抽出来喂给 H3，口型明显更准；
最后成片音轨再合并回完整混音（人声 + 伴奏），观众听到的还是整首歌。

三个子命令
  separate  调 ComfyUI 的 AudioSeparation 节点（audio-separation-nodes-comfyui）分离
            → <name>_vocals.wav（驱动口型）+ <name>_inst.wav（伴奏）
  mix       把 vocals + inst 合并回一条音轨（amix normalize=0，可各自加减益 dB）
  check     对比两条音轨的时长/峰值（确认合并没跑偏、没削波）

典型
  python -u mv_audio.py separate --song "G:\\歌.mp3" --out "G:\\我的MV" --also-mix
  python -u mv_audio.py mix --vocals v.wav --inst i.wav --out mix.wav
  python -u mv_audio.py check --a mix.wav --b "G:\\歌.mp3"

说明：纯标准库 + 本机 ffmpeg；HTTP/轮询/下载复用 mv_build.py（同目录）。
分离本身在 ComfyUI 里跑 GPU，首次会下载分离模型。
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

BASE = Path(__file__).resolve().parent
SKILL = BASE.parent
sys.path.insert(0, str(BASE))
import mv_build as M  # noqa: E402  (复用 HTTP / ffmpeg / 探测工具)

SEP_TEMPLATE = "mv_separate_template.json"
N_VOCALS = "5"   # SaveAudioAdvanced → vocals
N_INST = "6"     # SaveAudioAdvanced → inst


# ---------------------------------------------------------------- 模板
def load_template(name: str = SEP_TEMPLATE) -> dict:
    for cand in (SKILL / "assets" / name, BASE / name):
        if cand.exists():
            return json.loads(cand.read_text(encoding="utf-8"))
    raise FileNotFoundError(f"找不到分离模板 {name}（应在 assets/ 下）")


def build_workflow(tpl: dict, song_name: str, prefix: str,
                   chunk_length: float, chunk_overlap: float, fade: str) -> dict:
    w = M.deepcopy(tpl)
    w["1"]["inputs"]["audio"] = song_name
    w["2"]["inputs"]["chunk_fade_shape"] = fade
    w["2"]["inputs"]["chunk_length"] = float(chunk_length)
    w["2"]["inputs"]["chunk_overlap"] = float(chunk_overlap)
    w[N_VOCALS]["inputs"]["filename_prefix"] = f"{prefix}/vocals"
    w[N_INST]["inputs"]["filename_prefix"] = f"{prefix}/inst"
    return w


def first_audio(node_output: dict):
    for kind in ("audio", "audios", "files", "images"):
        for it in node_output.get(kind) or []:
            if isinstance(it, dict) and it.get("filename"):
                return it
    return None


# ---------------------------------------------------------------- 核心
def do_separate(url: str, song: Path, out_dir: Path, chunk_length: float = 10.0,
                chunk_overlap: float = 0.1, fade: str = "linear",
                timeout: float = 3600.0, ffmpeg_bin: str = "",
                also_mix: bool = False, vocal_gain: float = 0.0,
                inst_gain: float = 0.0) -> dict:
    song = Path(song).expanduser().resolve()
    out_dir = Path(out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    if not song.exists():
        raise FileNotFoundError(f"歌曲不存在：{song}")

    ffmpeg, ffprobe = M.which_ffmpeg(ffmpeg_bin)
    st = M.check_server(url)
    dev = (st.get("devices") or [{}])[0]
    print(f"ComfyUI {url} OK  {dev.get('name', '?')}  "
          f"空闲VRAM {dev.get('vram_free', 0) / 2**30:.1f}GB")
    if not M.check_node(url, "AudioSeparation"):
        raise RuntimeError(
            "服务器上没有 AudioSeparation 节点。装 ComfyUI 的 "
            "`audio-separation-nodes-comfyui`（或 ComfyUI ≥0.44 自带），再重试。")

    tpl = load_template()
    print(f"上传歌曲 …（{song.name}）")
    song_name = M.upload_asset(url, song)
    print(f"  input: {song_name}")

    wf = build_workflow(tpl, song_name, f"MV_SEP/{song.stem[:40]}",
                        chunk_length, chunk_overlap, fade)
    t0 = time.time()
    pid = M.submit(url, wf)
    print(f"[入队] 人声分离 prompt_id={pid}（首次可能要下载分离模型，耐心等）")

    entry, status = M.wait_prompt(url, pid, timeout, interval=6.0)
    if not entry or status != "success":
        msg = ""
        if entry:
            errs = [m for m in entry.get("messages", []) if m and m[0] == "execution_error"]
            msg = str(errs[:1])[:800]
        raise RuntimeError(f"分离失败（{status}）{msg}")
    print(f"[完成] 分离耗时 {time.time() - t0:.1f}s")

    outs = entry.get("outputs") or {}
    voc_item = first_audio(outs.get(N_VOCALS, {}))
    inst_item = first_audio(outs.get(N_INST, {}))
    if not voc_item or not inst_item:
        raise RuntimeError(f"分离没有产出音频文件：{json.dumps(outs, ensure_ascii=False)[:600]}")

    stem = song.stem[:40]
    voc_flac = M.download_view(url, voc_item, out_dir / f"{stem}_vocals.flac")
    inst_flac = M.download_view(url, inst_item, out_dir / f"{stem}_inst.flac")

    voc_wav = out_dir / f"{stem}_vocals.wav"
    inst_wav = out_dir / f"{stem}_inst.wav"
    for src, dst in ((voc_flac, voc_wav), (inst_flac, inst_wav)):
        subprocess.run([ffmpeg, "-y", "-v", "error", "-i", str(src),
                        "-c:a", "pcm_s16le", str(dst)], check=True)
    for src in (voc_flac, inst_flac):
        try:
            src.unlink()
        except Exception:
            pass

    try:
        d_song = M.probe_duration(ffprobe, song)
        d_voc = M.probe_duration(ffprobe, voc_wav)
        d_inst = M.probe_duration(ffprobe, inst_wav)
        print(f"时长：原曲 {d_song:.3f}s / 人声 {d_voc:.3f}s / 伴奏 {d_inst:.3f}s")
    except Exception:
        d_song = 0.0

    result = {"song": str(song), "vocals": str(voc_wav), "inst": str(inst_wav),
              "duration": round(d_song, 3), "prompt_id": pid,
              "elapsed": round(time.time() - t0, 1)}

    if also_mix:
        mix_wav = out_dir / f"{stem}_mix.wav"
        mix_audio(voc_wav, inst_wav, mix_wav, vocal_gain, inst_gain, ffmpeg)
        result["mix"] = str(mix_wav)
        print(f"合并：{mix_wav.name}")

    print("人声 →", voc_wav)
    print("伴奏 →", inst_wav)
    if result.get("mix"):
        print("合并 →", result["mix"])
    return result


def mix_audio(vocals: Path, inst: Path, out: Path, vocal_gain: float = 0.0,
              inst_gain: float = 0.0, ffmpeg: str = "ffmpeg",
              duration: float | None = None) -> Path:
    """人声 + 伴奏 → 一条音轨。normalize=0 保持原始电平，避免 amix 自动降音量。"""
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    fc = (f"[0:a]volume={vocal_gain}dB[v];"
          f"[1:a]volume={inst_gain}dB[i];"
          f"[v][i]amix=inputs=2:duration=longest:normalize=0[a]")
    cmd = [ffmpeg, "-y", "-v", "error", "-i", str(vocals), "-i", str(inst),
           "-filter_complex", fc, "-map", "[a]", "-c:a", "pcm_s16le"]
    if duration and duration > 0:
        cmd += ["-t", f"{duration:.3f}"]
    cmd += [str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
    if r.returncode != 0:
        raise RuntimeError(f"合并失败：{(r.stderr or '')[-800:]}")
    return out


def peak_db(ffmpeg: str, path: Path):
    """返回 (峰值dBFS, 平均dBFS)。"""
    r = subprocess.run([ffmpeg, "-hide_banner", "-v", "info", "-i", str(path),
                        "-af", "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True, errors="replace")
    peak = mean = None
    for line in (r.stderr or "").splitlines():
        if "max_volume:" in line:
            try:
                peak = float(line.split("max_volume:")[1].split("dB")[0].strip())
            except Exception:
                pass
        if "mean_volume:" in line:
            try:
                mean = float(line.split("mean_volume:")[1].split("dB")[0].strip())
            except Exception:
                pass
    return peak, mean


# ---------------------------------------------------------------- CLI
def cmd_separate(args) -> int:
    res = do_separate(args.url or M.DEFAULT_URL, Path(args.song), Path(args.out),
                      args.chunk_length, args.chunk_overlap, args.fade,
                      args.timeout, args.ffmpeg, args.also_mix,
                      args.vocal_gain, args.inst_gain)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


def cmd_mix(args) -> int:
    ffmpeg, ffprobe = M.which_ffmpeg(args.ffmpeg)
    out = mix_audio(Path(args.vocals), Path(args.inst), Path(args.out),
                    args.vocal_gain, args.inst_gain, ffmpeg, args.duration)
    d = M.probe_duration(ffprobe, out)
    pk, mn = peak_db(ffmpeg, out)
    print(f"合并完成：{out}  {d:.3f}s  峰值 {pk}dB  平均 {mn}dB")
    return 0


def cmd_check(args) -> int:
    ffmpeg, ffprobe = M.which_ffmpeg(args.ffmpeg)
    rows = []
    for label, p in (("A", args.a), ("B", args.b)):
        p = Path(p)
        if not p.exists():
            print(f"[跳过] {label} 不存在：{p}")
            continue
        rows.append((label, p.name, M.probe_duration(ffprobe, p),
                     *peak_db(ffmpeg, p)))
    if len(rows) == 2:
        print(f"{'':4} {'文件':34} {'时长':>9} {'峰值':>7} {'平均':>7}")
        for label, name, d, pk, mn in rows:
            print(f"{label:4} {name[:34]:34} {d:9.3f} {str(pk):>7} {str(mn):>7}")
        diff = abs(rows[0][2] - rows[1][2])
        print(f"时长差 {diff:.3f}s " + ("OK（<0.05s）" if diff < 0.05 else "⚠ 偏大，检查是否裁过"))
    else:
        for label, name, d, pk, mn in rows:
            print(f"{label} {name} {d:.3f}s 峰值 {pk}dB 平均 {mn}dB")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="人声分离 + 最后合并（一键 MV 配套）")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("separate", help="分离人声/伴奏（调 ComfyUI AudioSeparation）")
    p.add_argument("--song", required=True)
    p.add_argument("--out", default="", help="输出目录（默认歌曲所在目录）")
    p.add_argument("--url", default="", help="ComfyUI 地址，默认 http://127.0.0.1:7188")
    p.add_argument("--chunk-length", type=float, default=10.0)
    p.add_argument("--chunk-overlap", type=float, default=0.1)
    p.add_argument("--fade", default="linear",
                   choices=["linear", "half_sine", "logarithmic", "exponential"])
    p.add_argument("--timeout", type=float, default=3600.0)
    p.add_argument("--also-mix", action="store_true", help="顺便合并一条 <name>_mix.wav")
    p.add_argument("--vocal-gain", type=float, default=0.0, help="人声增益 dB（--also-mix 时生效）")
    p.add_argument("--inst-gain", type=float, default=0.0, help="伴奏增益 dB（--also-mix 时生效）")
    p.add_argument("--ffmpeg", default="")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_separate)

    p = sub.add_parser("mix", help="人声 + 伴奏 合并成一条音轨")
    p.add_argument("--vocals", required=True)
    p.add_argument("--inst", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--vocal-gain", type=float, default=0.0)
    p.add_argument("--inst-gain", type=float, default=0.0)
    p.add_argument("--duration", type=float, default=None, help="裁到指定秒数（可选）")
    p.add_argument("--ffmpeg", default="")
    p.set_defaults(func=cmd_mix)

    p = sub.add_parser("check", help="对比两条音轨的时长/峰值")
    p.add_argument("--a", required=True)
    p.add_argument("--b", required=True)
    p.add_argument("--ffmpeg", default="")
    p.set_defaults(func=cmd_check)

    args = ap.parse_args(argv)
    if args.func is cmd_separate and not args.out:
        args.out = str(Path(args.song).expanduser().resolve().parent)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
