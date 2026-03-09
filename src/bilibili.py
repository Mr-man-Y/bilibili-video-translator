#!/usr/bin/env python3
"""
B站 API 模块
解决反爬虫限制，下载视频
"""
import os
import json
import requests
import subprocess


class BilibiliVideo:
    """B站视频处理"""
    
    def __init__(self, bvid: str):
        self.bvid = bvid
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Referer": "https://www.bilibili.com/",
            "Accept": "*/*"
        }
    
    def get_cid(self):
        """获取视频CID"""
        url = f"https://api.bilibili.com/x/web-interface/view?bvid={self.bvid}"
        resp = requests.get(url, headers=self.headers)
        data = resp.json()
        if data.get('code') == 0:
            return data['data']['cid']
        raise Exception(f"获取CID失败: {data}")
    
    def get_playurl(self, quality: int = 80):
        """获取视频播放地址"""
        cid = self.get_cid()
        
        # 获取aid
        url = f"https://api.bilibili.com/x/web-interface/view?bvid={self.bvid}"
        resp = requests.get(url, headers=self.headers)
        data = resp.json()
        aid = data['data']['aid']
        
        # 获取播放地址 (fnval=0 返回 FLV 格式)
        playurl_url = f"https://api.bilibili.com/x/player/playurl"
        params = {
            "avid": aid,
            "cid": cid,
            "qn": quality,
            "fnval": 0
        }
        resp = requests.get(playurl_url, params=params, headers=self.headers)
        data = resp.json()
        
        if data.get('code') == 0:
            durl = data['data'].get('durl', [])
            if durl:
                return durl[0]['url']
        
        raise Exception(f"获取播放地址失败: {data}")
    
    def download(self, output_dir: str):
        """下载视频"""
        os.makedirs(output_dir, exist_ok=True)
        video_file = f"{output_dir}/video.flv"
        
        # 获取播放地址
        video_url = self.get_playurl()
        
        # 下载视频
        print(f"下载视频: {self.bvid}")
        cmd = f'curl -L -s "{video_url}" -H "User-Agent: Mozilla/5.0" -H "Referer: https://www.bilibili.com/" -o "{video_file}"'
        os.system(cmd)
        
        # 检查文件
        if os.path.exists(video_file) and os.path.getsize(video_file) > 1000:
            print(f"视频下载完成: {video_file} ({os.path.getsize(video_file)/1024/1024:.1f}MB)")
        else:
            raise Exception("视频下载失败")
        
        return video_file


if __name__ == "__main__":
    import sys
    bvid = sys.argv[1] if len(sys.argv) > 1 else "BV1x2NAzjEnV"
    video = BilibiliVideo(bvid)
    video.download("output")
