#!/usr/bin/env python3
"""
B站视频转英文工具 - 主程序
"""
import argparse
import os
import sys
import yaml

# 添加 src 目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from bilibili import BilibiliVideo
from aliyun import FunASR, QwenTranslator, QwenTTS
from video import VideoMerger
from subtitle import SubtitleParser


def load_config(config_file):
    """加载配置文件"""
    with open(config_file, 'r', encoding='utf-8') as f:
        return yaml.safe_load(f)


def main():
    parser = argparse.ArgumentParser(description='B站视频转英文工具')
    parser.add_argument('--bvid', required=True, help='B站视频BV号')
    parser.add_argument('--config', default='config/config.yaml', help='配置文件路径')
    parser.add_argument('--skip-download', action='store_true', help='跳过下载步骤')
    parser.add_argument('--skip-asr', action='store_true', help='跳过ASR步骤')
    parser.add_argument('--skip-tts', action='store_true', help='跳过TTS步骤')
    args = parser.parse_args()
    
    # 加载配置
    config = load_config(args.config)
    
    # 设置环境变量
    os.environ['DASHSCOPE_API_KEY'] = config['aliyun']['dashscope_api_key']
    
    # 创建输出目录
    output_dir = f"output/{args.bvid}"
    os.makedirs(output_dir, exist_ok=True)
    
    print(f"=" * 50)
    print(f"B站视频转英文工具")
    print(f"视频: {args.bvid}")
    print(f"=" * 50)
    
    # 步骤1: 下载视频
    if not args.skip_download:
        print("\n[1/5] 下载视频...")
        video = BilibiliVideo(args.bvid)
        video.download(output_dir)
        video_file = f"{output_dir}/video.flv"
    else:
        video_file = f"{output_dir}/video.flv"
        print(f"\n[1/5] 跳过下载，使用: {video_file}")
    
    # 步骤2: ASR生成字幕
    if not args.skip_asr:
        print("\n[2/5] 生成中文字幕...")
        asr = FunASR(
            config['aliyun']['dashscope_api_key'],
            config['aliyun']['oss']
        )
        asr.transcribe(video_file, output_dir)
        cn_subtitle = f"{output_dir}/subtitle_cn.srt"
    else:
        cn_subtitle = f"{output_dir}/subtitle_cn.srt"
        print(f"\n[2/5] 跳过ASR，使用: {cn_subtitle}")
    
    # 步骤3: 翻译字幕
    print("\n[3/5] 翻译字幕...")
    translator = QwenTranslator(config['aliyun']['dashscope_api_key'])
    translator.translate(cn_subtitle, f"{output_dir}/subtitle_en.srt")
    
    # 步骤4: TTS合成
    if not args.skip_tts:
        print("\n[4/5] TTS英文语音...")
        tts = QwenTTS(config['aliyun']['dashscope_api_key'])
        tts.synthesize(f"{output_dir}/subtitle_en.srt", output_dir)
        audio_file = f"{output_dir}/audio_en.wav"
    else:
        audio_file = f"{output_dir}/audio_en.wav"
        print(f"\n[4/5] 跳过TTS，使用: {audio_file}")
    
    # 步骤5: 合并视频
    print("\n[5/5] 合并视频...")
    merger = VideoMerger()
    merger.merge(
        video_file,
        audio_file,
        f"{output_dir}/subtitle_en.srt",
        f"{output_dir}/video_with_en_subtitle.mp4"
    )
    
    print("\n" + "=" * 50)
    print(f"✅ 处理完成!")
    print(f"输出文件: {output_dir}/video_with_en_subtitle.mp4")
    print("=" * 50)


if __name__ == "__main__":
    main()
