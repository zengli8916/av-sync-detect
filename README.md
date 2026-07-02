# AV Sync Detect

基于 [SyncNet](https://github.com/joonson/syncnet_python) 的视频声画同步检测工具。通过分析人脸唇形运动与音频的对应关系，自动检测音视频同步偏移。

## 功能

- 自动检测人脸说话视频中的声画同步偏移
- 输出偏移帧数、毫秒数和置信度
- 基于 ITU-R BT.1359 标准给出同步判定
- 支持 JSON 格式结果输出

## 依赖

- Python 3.10+
- FFmpeg
- PyTorch
- [syncnet_python](https://github.com/joonson/syncnet_python)（需单独 clone 并下载模型）

## 安装

```bash
# 1. Clone 本仓库
git clone https://github.com/zengli8916/av-sync-detect.git
cd av-sync-detect

# 2. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 3. Clone SyncNet 并安装依赖
git clone https://github.com/joonson/syncnet_python.git
cd syncnet_python
pip install torch torchvision torchaudio
pip install opencv-contrib-python scipy python-speech-features scenedetect tqdm
sh download_model.sh
cd ..
```

## 使用

### 快速检测（需在 syncnet_python 目录下运行完整 pipeline）

```bash
cd syncnet_python

# Step 1: 人脸检测 + 裁剪
python run_pipeline.py --videofile /path/to/video.mp4 --reference my_video --data_dir /tmp/output

# Step 2: 同步偏移分析
python run_syncnet.py --videofile /path/to/video.mp4 --reference my_video --data_dir /tmp/output
```

### 使用封装脚本

```bash
python detect_av_sync.py your_video.mp4
python detect_av_sync.py your_video.mp4 -o result.json
```

## 输出示例

```
AV offset:      -3
Min dist:       9.674
Confidence:     5.093
```

- **offset 负数**：音频滞后于画面（嘴先动，声音后出）
- **offset 正数**：音频超前于画面
- **Confidence > 2**：结果可信

## 修复不同步

检测到偏移后，可用 FFmpeg 快速修复：

```bash
# 音频滞后 100ms 的修复（将视频提前 100ms）
ffmpeg -y -itsoffset -0.1 -i input.mp4 -i input.mp4 -map 0:v -map 1:a -c copy output_fixed.mp4
```

## 参考标准

ITU-R BT.1359-1：
- 可察觉阈值：音频超前 +45ms / 滞后 -125ms
- 可接受范围：音频超前 +90ms / 滞后 -185ms

## License

MIT
