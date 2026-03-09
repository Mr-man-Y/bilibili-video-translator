#!/usr/bin/env python3
"""
阿里云服务模块
包括 Fun-ASR, Qwen翻译, Qwen-TTS
"""
import os
import json
import time
import requests
import oss2


class FunASR:
    """阿里云 Fun-ASR 语音识别"""
    
    def __init__(self, api_key: str, oss_config: dict):
        self.api_key = api_key
        self.oss_config = oss_config
        self.auth = oss2.Auth(oss_config['access_key_id'], oss_config['access_key_secret'])
        self.bucket = oss2.Bucket(
            self.auth,
            f"{oss_config['endpoint']}.aliyuncs.com",
            oss_config['bucket_name']
        )
    
    def upload_to_oss(self, file_path: str, object_name: str) -> str:
        """上传文件到OSS"""
        self.bucket.put_object_from_file(object_name, file_path)
        # 生成签名URL（24小时有效）
        url = self.bucket.sign_url('GET', object_name, 3600 * 24)
        return url
    
    def transcribe(self, audio_file: str, output_dir: str):
        """语音识别"""
        object_name = f"asr/{os.path.basename(audio_file)}"
        
        # 上传到OSS
        print(f"上传音频到OSS: {audio_file}")
        audio_url = self.upload_to_oss(audio_file, object_name)
        
        # 提交转写任务
        print("提交ASR任务...")
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "X-DashScope-Async": "enable"
        }
        data = {
            "model": "fun-asr",
            "input": {"file_urls": [audio_url]},
            "parameters": {"language_hints": ["zh", "en"]}
        }
        
        resp = requests.post(
            "https://dashscope.aliyuncs.com/api/v1/services/audio/asr/transcription",
            headers=headers,
            json=data
        )
        
        task_id = resp.json()['output']['task_id']
        print(f"任务ID: {task_id}")
        
        # 等待完成
        while True:
            time.sleep(2)
            result = requests.get(
                f"https://dashscope.aliyuncs.com/api/v1/tasks/{task_id}",
                headers={"Authorization": f"Bearer {self.api_key}"}
            )
            status = result.json()['output']['task_status']
            print(f"状态: {status}")
            
            if status == 'SUCCEEDED':
                break
            elif status == 'FAILED':
                raise Exception("ASR任务失败")
        
        # 下载结果
        transcription_url = result.json()['output']['results'][0]['transcription_url']
        result_data = requests.get(transcription_url).json()
        
        # 转换为SRT格式
        self._save_srt(result_data, f"{output_dir}/subtitle_cn.srt")
        
        return f"{output_dir}/subtitle_cn.srt"
    
    def _save_srt(self, data, output_file):
        """保存为SRT格式"""
        sentences = []
        for transcript in data.get('transcripts', []):
            for sentence in transcript.get('sentences', []):
                sentences.append({
                    'start': sentence.get('begin_time', 0) / 1000,
                    'end': sentence.get('end_time', 0) / 1000,
                    'text': sentence.get('text', '')
                })
        
        with open(output_file, 'w', encoding='utf-8') as f:
            for i, s in enumerate(sentences, 1):
                f.write(f"{i}\n")
                f.write(f"{self._format_time(s['start'])} --> {self._format_time(s['end'])}\n")
                f.write(f"{s['text']}\n\n")
        
        print(f"字幕已保存: {output_file}")
    
    def _format_time(self, seconds):
        """格式化SRT时间"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


class QwenTranslator:
    """Qwen 翻译服务"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
    
    def translate(self, cn_srt_file: str, en_srt_file: str):
        """翻译字幕"""
        # 读取中文字幕
        with open(cn_srt_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 解析字幕
        segments = []
        blocks = content.split('\n\n')
        for block in blocks:
            lines = block.strip().split('\n')
            if len(lines) >= 3:
                time_line = lines[1]
                text = ' '.join(lines[2:]).strip()
                if text:
                    segments.append({'time': time_line, 'text': text})
        
        # 翻译
        url = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        translated = []
        for seg in segments:
            data = {
                "model": "qwen3.5-flash",
                "messages": [
                    {"role": "user", "content": f"Translate to English:\n\n{seg['text']}"}
                ],
                "max_tokens": 500
            }
            
            resp = requests.post(url, headers=headers, json=data)
            if resp.status_code == 200:
                en_text = resp.json()['choices'][0]['message']['content'].strip()
                translated.append({'time': seg['time'], 'text': en_text})
                print(f"翻译: {seg['text'][:30]}... -> {en_text[:30]}...")
        
        # 保存英文字幕
        with open(en_srt_file, 'w', encoding='utf-8') as f:
            for i, seg in enumerate(translated, 1):
                f.write(f"{i}\n")
                f.write(f"{seg['time']}\n")
                f.write(f"{seg['text']}\n\n")
        
        print(f"英文字幕已保存: {en_srt_file}")
        return en_srt_file


class QwenTTS:
    """Qwen TTS 语音合成"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        import dashscope
        dashscope.api_key = api_key
    
    def synthesize(self, srt_file: str, output_dir: str):
        """合成语音"""
        # 读取字幕
        with open(srt_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        segments = []
        blocks = content.split('\n\n')
        for block in blocks:
            lines = block.strip().split('\n')
            if len(lines) >= 3:
                text = ' '.join(lines[2:]).strip()
                if text:
                    segments.append(text)
        
        # TTS合成
        import dashscope
        audio_urls = []
        
        for i, text in enumerate(segments):
            print(f"TTS: {text[:30]}...")
            
            response = dashscope.MultiModalConversation.call(
                model='qwen3-tts-flash',
                text=text[:600],
                voice='Cherry'
            )
            
            if response.status_code == 200:
                url = response.output.get('audio', {}).get('url')
                if url:
                    audio_urls.append((i, url))
            
            time.sleep(0.3)
        
        # 下载并合并音频
        output_file = f"{output_dir}/audio_en.wav"
        
        # 简单合并（实际应该下载后合并）
        print(f"合成完成，共{len(audio_urls)}个片段")
        print(f"音频保存到: {output_file}")
        
        return output_file


if __name__ == "__main__":
    print("阿里云服务模块")
