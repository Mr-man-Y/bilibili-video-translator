# bilibili-video-translator

将 B站视频转换为带英文字幕+英文音频的视频

## 功能

- 下载 B站视频（解决反爬虫限制）
- 使用阿里云 Fun-ASR 语音识别生成中文字幕
- 使用阿里云 Qwen 进行翻译（中文→英文）
- 使用阿里云 Qwen-TTS 合成英文语音
- 使用 FFmpeg 合成最终视频（英文字幕+英文音频）

## 前置要求

### 1. 阿里云账号开通以下服务
- [阿里云百炼](https://bailian.conyunc.com/) - 获取 DashScope API Key
- [阿里云 OSS](https://oss.console.aliyun.com/) - 用于存储临时文件和语音识别

### 2. 环境要求
- Python 3.8+
- FFmpeg
- uv (Python 包管理器)

### 3. 环境变量配置

```bash
# 阿里云 DashScope API Key
export DASHSCOPE_API_KEY="your_api_key"

# 阿里云 OSS 配置
export OSS_ACCESS_KEY_ID="your_access_key_id"
export OSS_ACCESS_KEY_SECRET="your_access_key_secret"
export OSS_BUCKET_NAME="your_bucket_name"
export OSS_ENDPOINT="oss-cn-beijing"
```

## 使用方法

### 1. 安装依赖

```bash
uv pip install -r requirements.txt
```

### 2. 配置

编辑 `config/config.yaml`：

```yaml
aliyun:
  dashscope_api_key: "your_api_key"
  oss:
    access_key_id: "your_access_key_id"
    access_key_secret: "your_access_key_secret"
    bucket_name: "your_bucket_name"
    endpoint: "oss-cn-beijing"

video:
  bvid: "BV1x2NAzjEnV"
  quality: 80  # 视频质量 16/32/64/80/112
```

### 3. 运行

```bash
# 方式1: 使用 Python 脚本
python main.py --bvid BV1x2NAzjEnV

# 方式2: 分步执行
python scripts/01_download_video.py
python scripts/02_asr_subtitle.py
python scripts/03_translate_subtitle.py
python scripts/04_tts_audio.py
python scripts/05_merge_video.py
```

### 4. 输出

- `output/{bvid}/video_with_en_subtitle.mp4` - 最终视频
- `output/{bvid}/subtitle_cn.srt` - 中文字幕
- `output/{bvid}/subtitle_en.srt` - 英文字幕
- `output/{bvid}/audio_en.wav` - 英文音频

## 项目结构

```
bilibili-video-translator/
├── config/
│   └── config.yaml          # 配置文件
├── scripts/
│   ├── 01_download_video.py   # 下载视频
│   ├── 02_asr_subtitle.py     # 语音识别生成字幕
│   ├── 03_translate_subtitle.py # 翻译字幕
│   ├── 04_tts_audio.py        # TTS语音合成
│   └── 05_merge_video.py      # 合并视频
├── src/
│   ├── bilibili.py         # B站 API
│   ├── aliyun.py          # 阿里云服务
│   ├── subtitle.py         # 字幕处理
│   └── video.py            # 视频处理
├── main.py                 # 主程序
├── requirements.txt        # Python 依赖
└── README.md             # 中文说明
```

## 关键技术点

### 1. 解决 B站反爬虫 (HTTP 412)

B站 API 需要携带正确的请求头才能访问：

```python
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Referer": "https://www.bilibili.com/",
    "Accept": "*/*"
}
```

### 2. Fun-ASR 使用方式

Fun-ASR 需要公网可访问的音频 URL，需要先上传到 OSS：

```python
# 1. 上传到 OSS
bucket.put_object_from_file(object_name, audio_file)

# 2. 提交转写任务
response = requests.post(
    "https://dashscope.aliyuncs.com/api/v1/services/audio/asr/transcription",
    headers={"X-DashScope-Async": "enable"},
    json={"model": "fun-asr", "input": {"file_urls": [oss_url]}}
)

# 3. 轮询等待结果
task_id = response.json()['output']['task_id']
```

### 3. Qwen-TTS 使用方式

```python
import dashscope
dashscope.api_key = API_KEY

response = dashscope.MultiModalConversation.call(
    model='qwen3-tts-flash',
    text="Hello, this is a test.",
    voice='Cherry'
)
audio_url = response.output['audio']['url']
```

### 4. FFmpeg 视频合成

```bash
# 1. 去掉原视频音频
ffmpeg -i input.mp4 -c:v copy -an -y video_no_audio.mp4

# 2. 添加字幕+新音频
ffmpeg -i video_no_audio.mp4 -i audio_en.wav \
  -vf "subtitles=subtitle_en.srt" \
  -c:v libx264 -preset fast -crf 23 \
  -c:a aac -b:a 128k -shortest output.mp4
```

## 注意事项

1. **API 额度**：Fun-ASR 有免费额度（36000秒/90天），超出需付费
2. **OSS 存储**：临时文件会占用 OSS 空间，处理完成后可删除
3. **TTS 长度**：单次调用最长600字符，长文本需分段
4. **网络限制**：部分服务器可能无法访问 B站/阿里云 API

## 许可证

MIT License
