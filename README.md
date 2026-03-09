# B站视频转英文工具 (bilibili-video-translator)

[English](./README_EN.md) | 中文

将 B站中文视频转换为带**英文字幕+英文音频**的视频。

## 功能特点

- ✅ 下载 B站视频（自动解决反爬虫限制）
- ✅ 语音识别生成中文字幕（阿里云 Fun-ASR）
- ✅ 智能翻译中文字幕为英文（阿里云 Qwen）
- ✅ TTS 英文语音合成（阿里云 Qwen-TTS）
- ✅ 视频合成（FFmpeg）

## 快速开始

### 前置要求

1. **阿里云账号**（需开通以下服务）
   - [阿里云百炼](https://bailian.console.aliyun.com/) - 获取 API Key
   - [阿里云 OSS](https://oss.console.aliyun.com/) - 存储临时文件

2. **环境要求**
   - Python 3.8+
   - FFmpeg
   - uv 包管理器

### 安装

```bash
# 克隆项目
git clone https://github.com/yourusername/bilibili-video-translator.git
cd bilibili-video-translator

# 安装依赖
uv pip install -r requirements.txt
```

### 配置

1. 复制配置示例文件：

```bash
cp config/config.yaml.example config/config.yaml
```

2. 编辑 `config/config.yaml`，填入你的配置：

```yaml
aliyun:
  # 阿里云百炼 API Key (必填)
  dashscope_api_key: "sk-xxxxx"
  
  # 阿里云 OSS 配置 (必填)
  oss:
    access_key_id: "your_access_key_id"
    access_key_secret: "your_access_key_secret"
    bucket_name: "your-bucket-name"
    endpoint: "oss-cn-beijing"  # 根据你的OSS地域选择

video:
  # 要处理的 B站视频 BV号
  bvid: "BV1x2NAzjEnV"
  
  # 视频质量: 16(360P), 32(480P), 64(720P), 80(1080P), 112(1080P+)
  quality: 80
```

### 运行

```bash
# 处理视频
python main.py --bvid BV1x2NAzjEnV

# 或者指定配置文件
python main.py --bvid BV1x2NAzjEnV --config config/prod.yaml
```

### 输出

处理完成后，结果保存在 `output/{BV号}/` 目录：

```
output/BV1x2NAzjEnV/
├── video_with_en_subtitle.mp4  # 最终视频
├── subtitle_cn.srt             # 中文字幕
├── subtitle_en.srt            # 英文字幕
└── audio_en.wav                # 英文音频
```

## 详细文档

### 1. B站视频下载

项目使用 B站官方 API 获取播放地址，自动处理反爬虫限制。

```python
from src.bilibili import BilibiliVideo

video = BilibiliVideo("BV1x2NAzjEnV")
video_url = video.get_playurl()
video.download()
```

### 2. 语音识别

使用阿里云 Fun-ASR 将视频音频转为文字字幕。

```python
from src.aliyun import FunASR

asr = FunASR(api_key, oss_config)
subtitle = asr.transcribe(audio_file)
```

### 3. 翻译

使用阿里云 Qwen 大模型翻译字幕。

```python
from src.aliyun import QwenTranslator

translator = QwenTranslator(api_key)
en_subtitle = translator.translate(cn_subtitle)
```

### 4. TTS 语音合成

使用阿里云 Qwen-TTS 合成英文语音。

```python
from src.aliyun import QwenTTS

tts = QwenTTS(api_key)
audio = tts.synthesize(text)
```

### 5. 视频合成

使用 FFmpeg 合成最终视频。

```python
from src.video import VideoMerger

merger = VideoMerger()
merger.merge(video_file, audio_file, subtitle_file)
```

## 常见问题

### Q: 视频下载失败，显示 HTTP 412 错误

A: 确保请求携带正确的 User-Agent 和 Referer 头，项目已自动处理。

### Q: Fun-ASR 返回 "api does not support"

A: 你的 API Key 可能没有开通语音识别服务，请到阿里云百炼控制台开通。

### Q: TTS 合成失败

A: 检查音色名称是否正确，常用音色：Cherry, Azure, Emma。

### Q: 生成的视频没有字幕

A: 确保系统安装了中文字体，或在 FFmpeg 命令中指定字体路径。

## 技术栈

- **Python 3.8+** - 主语言
- **阿里云百炼** - ASR/TTS/翻译
- **阿里云 OSS** - 文件存储
- **FFmpeg** - 视频处理
- **PyYAML** - 配置管理

## 费用说明

| 服务 | 免费额度 | 收费标准 |
|------|----------|----------|
| Fun-ASR | 36000秒/90天 | ¥0.00022/秒 |
| Qwen-TTS | 暂无 | ¥0.002/千字符 |
| Qwen 翻译 | 暂无 | ¥0.001/千token |

## 贡献

欢迎提交 Issue 和 PR！

## 许可证

MIT License - see [LICENSE](LICENSE) for details.
