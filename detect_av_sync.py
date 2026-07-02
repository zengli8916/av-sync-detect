#!/usr/bin/env python3
"""
视频声画同步检测工具
基于 SyncNet 模型，检测人脸说话视频中音频与唇形的同步偏移。

用法:
    python detect_av_sync.py <视频路径>
    python detect_av_sync.py video.mp4 --output result.json

输出:
    - offset: 偏移帧数（正数=音频超前，负数=音频滞后）
    - confidence: 置信度分数（越高越可信）
    - offset_ms: 换算成毫秒的偏移量
"""

import sys
import json
import argparse
from pathlib import Path


def detect_sync(video_path: str, verbose: bool = False):
    """检测视频声画同步偏移"""
    from syncnet import SyncNetInstance

    video = Path(video_path)
    if not video.exists():
        print(f"错误: 文件不存在 - {video_path}")
        sys.exit(1)

    print(f"正在分析: {video.name}")
    print("步骤: 人脸检测 → 唇形特征提取 → 音频特征提取 → 同步对比")
    print("-" * 50)

    # 初始化 SyncNet
    syncnet = SyncNetInstance()

    # 运行检测
    try:
        result = syncnet.evaluate(video_path=str(video))
    except Exception as e:
        print(f"分析出错: {e}")
        print("\n可能原因:")
        print("  1. 视频中没有检测到人脸")
        print("  2. 人脸区域太小或模糊")
        print("  3. 视频格式不支持（试试先用 ffmpeg 转为 mp4）")
        sys.exit(1)

    # 解析结果
    if isinstance(result, tuple):
        if len(result) == 3:
            offset, confidence, min_dist = result
        elif len(result) == 2:
            offset, confidence = result
            min_dist = None
        else:
            offset = result[0]
            confidence = 0
            min_dist = None
    else:
        print(f"意外的返回格式: {result}")
        sys.exit(1)

    # 假设 25fps 计算毫秒偏移
    fps = 25
    offset_ms = (offset / fps) * 1000 if offset is not None else 0

    # 输出结果
    print(f"\n{'='*50}")
    print(f"检测结果:")
    print(f"{'='*50}")
    print(f"  偏移帧数:   {offset} 帧")
    print(f"  偏移时间:   {offset_ms:.1f} ms")
    print(f"  置信度:     {confidence:.4f}")
    if min_dist is not None:
        print(f"  最小距离:   {min_dist:.4f}")
    print(f"{'='*50}")

    # 解读
    if abs(offset_ms) < 40:
        verdict = "✅ 同步良好（偏移 < 40ms，人类几乎无法察觉）"
    elif abs(offset_ms) < 90:
        verdict = "⚠️  轻微不同步（可察觉但可接受）"
    else:
        verdict = "❌ 明显不同步（需要修复）"

    direction = ""
    if offset_ms > 0:
        direction = "音频超前画面"
    elif offset_ms < 0:
        direction = "音频滞后于画面"

    print(f"\n  判定: {verdict}")
    if direction:
        print(f"  方向: {direction}")
    print(f"\n  参考标准 (ITU-R BT.1359):")
    print(f"    可察觉: 音频超前 +45ms / 滞后 -125ms")
    print(f"    可接受: 音频超前 +90ms / 滞后 -185ms")

    return {
        "file": str(video),
        "offset_frames": int(offset) if offset is not None else 0,
        "offset_ms": round(offset_ms, 1),
        "confidence": round(float(confidence), 4),
        "min_dist": round(float(min_dist), 4) if min_dist is not None else None,
        "verdict": verdict,
    }


def main():
    parser = argparse.ArgumentParser(description="视频声画同步检测（基于 SyncNet）")
    parser.add_argument("video", help="要分析的视频文件路径")
    parser.add_argument("--output", "-o", help="将结果保存为 JSON 文件")
    parser.add_argument("--verbose", "-v", action="store_true", help="显示详细日志")

    args = parser.parse_args()
    result = detect_sync(args.video, verbose=args.verbose)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f"\n结果已保存到: {args.output}")


if __name__ == "__main__":
    main()
