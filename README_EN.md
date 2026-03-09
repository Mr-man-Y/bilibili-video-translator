# Bilibili Video Translator (bilibili-video-translator)

[中文](./README.md) | English

Convert Bilibili Chinese videos to videos with **English subtitles + English audio**.

## Features

- ✅ Download Bilibili videos (auto-handles anti-crawler restrictions)
- ✅ ASR to generate Chinese subtitles (Alibaba Cloud Fun-ASR)
- ✅ Translate Chinese subtitles to English (Alibaba Cloud Qwen)
- ✅ TTS English voice synthesis (Alibaba Cloud Qwen-TTS)
- ✅ Video merging (FFmpeg)

## Quick Start

### Prerequisites

1. **Alibaba Cloud Account** (requires activation)
   - [Alibaba Cloud Bailian](https://bailian.console.aliyun.com/) - Get API Key
   - [Alibaba Cloud OSS](https://oss.console.aliyun.com/) - For file storage

2. **Environment Requirements**
   - Python 3.8+
   - FFmpeg
   - uv package manager

### Installation

```bash
# Clone project
git clone https://github.com/yourusername/bilibili-video-translator.git
cd bilibili-video-translator

# Install dependencies
uv pip install -r requirements.txt
```

### Configuration

1. Copy config example:

```bash
cp config/config.yaml.example config/config.yaml
```

2. Edit `config/config.yaml`:

```yaml
aliyun:
  # Alibaba Cloud Bailian API Key (required)
  dashscope_api_key: "sk-xxxxx"
  
  # Alibaba Cloud OSS config (required)
  oss:
    access_key_id: "your_access_key_id"
    access_key_secret: "your_access_key_secret"
    bucket_name: "your-bucket-name"
    endpoint: "oss-cn-beijing"

video:
  # Bilibili video BV号
  bvid: "BV1x2NAzjEnV"
  
  # Video quality: 16(360P), 32(480P), 64(720P), 80(1080P), 112(1080P+)
  quality: 80
```

### Run

```bash
# Process video
python main.py --bvid BV1x2NAzjEnV

# Or specify config file
python main.py --bvid BV1x2NAzjEnV --config config/prod.yaml
```

### Output

Results saved in `output/{bvid}/`:

```
output/BV1x2NAzjEnV/
├── video_with_en_subtitle.mp4  # Final video
├── subtitle_cn.srt             # Chinese subtitles
├── subtitle_en.srt            # English subtitles
└── audio_en.wav                # English audio
```

## Documentation

### 1. Bilibili Video Download

Uses Bilibili official API to get playback URLs, automatically handles anti-crawler restrictions.

```python
from src.bilibili import BilibiliVideo

video = BilibiliVideo("BV1x2NAzjEnV")
video_url = video.get_playurl()
video.download()
```

### 2. Speech Recognition (ASR)

Use Alibaba Cloud Fun-ASR to convert video audio to text subtitles.

```python
from src.aliyun import FunASR

asr = FunASR(api_key, oss_config)
subtitle = asr.transcribe(audio_file)
```

### 3. Translation

Use Alibaba Cloud Qwen LLM to translate subtitles.

```python
from src.aliyun import QwenTranslator

translator = QwenTranslator(api_key)
en_subtitle = translator.translate(cn_subtitle)
```

### 4. TTS Voice Synthesis

Use Alibaba Cloud Qwen-TTS to synthesize English voice.

```python
from src.aliyun import QwenTTS

tts = QwenTTS(api_key)
audio = tts.synthesize(text)
```

### 5. Video Merging

Use FFmpeg to merge final video.

```python
from src.video import VideoMerger

merger = VideoMerger()
merger.merge(video_file, audio_file, subtitle_file)
```

## FAQ

### Q: Video download failed, HTTP 412 error

A: Make sure the request carries correct User-Agent and Referer headers. The project handles this automatically.

### Q: Fun-ASR returns "api does not support"

A: Your API Key may not have speech recognition service enabled. Please activate it in Alibaba Cloud Bailian console.

### Q: TTS synthesis failed

A: Check if the voice name is correct. Common voices: Cherry, Azure, Emma.

### Q: Generated video has no subtitles

A: Ensure the system has Chinese fonts installed, or specify font path in FFmpeg command.

## Tech Stack

- **Python 3.8+** - Main language
- **Alibaba Cloud Bailian** - ASR/TTS/Translation
- **Alibaba Cloud OSS** - File storage
- **FFmpeg** - Video processing
- **PyYAML** - Configuration management

## Pricing

| Service | Free Tier | Rate |
|---------|-----------|------|
| Fun-ASR | 36000s/90 days | ¥0.00022/s |
| Qwen-TTS | None | ¥0.002/1k chars |
| Qwen Translation | None | ¥0.001/1k tokens |

## Contributing

Issues and PRs are welcome!

## License

MIT License - see [LICENSE](LICENSE) for details.
