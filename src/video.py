#!/usr/bin/env python3
"""
视频处理模块
使用 FFmpeg 合并视频
"""
import os
import subprocess


class VideoMerger:
    """视频合并"""
    
    def __init__(self, ffmpeg_path: str = None):
        self.ffmpeg_path = ffmpeg_path or 'ffmpeg'
    
    def merge(self, video_file: str, audio_file: str, subtitle_file: str, output_file: str):
        """合并视频"""
        # 检查文件
        if not os.path.exists(video_file):
            raise Exception(f"视频文件不存在: {video_file}")
        if not os.path.exists(audio_file):
            raise Exception(f"音频文件不存在: {audio_file}")
        if not os.path.exists(subtitle_file):
            raise Exception(f"字幕文件不存在: {subtitle_file}")
        
        print(f"合并视频: {video_file}")
        print(f"添加音频: {audio_file}")
        print(f"添加字幕: {subtitle_file}")
        
        # 步骤1: 去掉原视频音频
        video_no_audio = video_file.replace('.flv', '_noaudio.mp4')
        cmd1 = [
            self.ffmpeg_path,
            '-i', video_file,
            '-c:v', 'copy',
            '-an',
            '-y',
            video_no_audio
        ]
        subprocess.run(cmd1, capture_output=True)
        
        # 步骤2: 添加字幕和音频
        cmd2 = [
            self.ffmpeg_path,
            '-i', video_no_audio,
            '-i', audio_file,
            '-vf', f'subtitles={subtitle_file}',
            '-c:v', 'libx264', '-preset', 'fast', '-crf', '23',
            '-c:a', 'aac', '-b:a', '128k',
            '-shortest',
            '-y',
            output_file
        ]
        result = subprocess.run(cmd2, capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"FFmpeg错误: {result.stderr}")
            raise Exception("视频合并失败")
        
        print(f"视频已保存: {output_file}")
        
        # 清理临时文件
        if os.path.exists(video_no_audio):
            os.remove(video_no_audio)
        
        return output_file


if __name__ == "__main__":
    merger = VideoMerger()
    print("视频处理模块")
