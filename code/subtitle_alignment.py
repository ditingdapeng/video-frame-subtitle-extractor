#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
B站视频字幕与视觉时间戳对齐融合工具
功能：将字幕文件(SRT)与视觉时间戳索引进行匹配，生成富文本格式输出
"""

import os
import re
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional

# 配置参数
SUBTITLE_DIR = '/Users/dapeng/Code/py/subtitle'
VISUAL_INDEX_FILE = '/Users/dapeng/Code/py/output/complete_timestamp_index.txt'
OUTPUT_DIR = '/Users/dapeng/Code/py/output'

class SubtitleEntry:
    """字幕条目类"""
    def __init__(self, index: int, start_time: str, end_time: str, text: str):
        self.index = index
        self.start_time = start_time
        self.end_time = end_time
        self.text = text.strip()
        self.start_seconds = self._time_to_seconds(start_time)
        self.end_seconds = self._time_to_seconds(end_time)
    
    def _time_to_seconds(self, time_str: str) -> float:
        """将时间字符串转换为秒数"""
        # 处理格式: 0:0:1,5 -> 00:00:01.500
        time_str = time_str.replace(',', '.')
        parts = time_str.split(':')
        if len(parts) == 3:
            hours, minutes, seconds = parts
            return int(hours) * 3600 + int(minutes) * 60 + float(seconds)
        return 0.0

class VisualTimestamp:
    """视觉时间戳类"""
    def __init__(self, video_name: str, timestamp: str, image_name: str):
        self.video_name = video_name
        self.timestamp = timestamp
        self.image_name = image_name
        self.seconds = self._time_to_seconds(timestamp)
    
    def _time_to_seconds(self, time_str: str) -> float:
        """将时间字符串转换为秒数"""
        # 处理格式: 00:00:05 -> 5.0
        parts = time_str.split(':')
        if len(parts) == 3:
            hours, minutes, seconds = parts
            return int(hours) * 3600 + int(minutes) * 60 + int(seconds)
        return 0.0

class SubtitleAlignmentProcessor:
    """字幕对齐处理器"""
    
    def __init__(self):
        self.subtitle_entries: List[SubtitleEntry] = []
        self.visual_timestamps: List[VisualTimestamp] = []
    
    def parse_srt_file(self, srt_file_path: str) -> List[SubtitleEntry]:
        """解析SRT字幕文件"""
        entries = []
        
        with open(srt_file_path, 'r', encoding='utf-8') as f:
            content = f.read().strip()
        
        # 按空行分割字幕块
        blocks = re.split(r'\n\s*\n', content)
        
        for block in blocks:
            lines = block.strip().split('\n')
            if len(lines) >= 3:
                try:
                    index = int(lines[0])
                    time_line = lines[1]
                    text = '\n'.join(lines[2:])
                    
                    # 解析时间戳
                    time_match = re.match(r'(\d+:\d+:\d+,\d+)\s*-->\s*(\d+:\d+:\d+,\d+)', time_line)
                    if time_match:
                        start_time = time_match.group(1)
                        end_time = time_match.group(2)
                        entries.append(SubtitleEntry(index, start_time, end_time, text))
                except (ValueError, IndexError):
                    continue
        
        return entries
    
    def parse_visual_index(self, index_file_path: str) -> List[VisualTimestamp]:
        """解析视觉时间戳索引文件"""
        timestamps = []
        
        with open(index_file_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line.startswith('- ') and ':' in line:
                    # 格式: - 视频名: 时间戳: 图片文件名
                    parts = line[2:].split(': ')
                    if len(parts) >= 3:
                        video_name = parts[0]
                        timestamp = parts[1]
                        image_name = parts[2]
                        timestamps.append(VisualTimestamp(video_name, timestamp, image_name))
        
        return timestamps
    
    def find_matching_image(self, subtitle_entry: SubtitleEntry, video_name: str) -> Optional[str]:
        """为字幕条目找到匹配的图片"""
        # 计算字幕的中间时间点
        mid_time = (subtitle_entry.start_seconds + subtitle_entry.end_seconds) / 2
        
        # 找到最接近的视觉时间戳
        best_match = None
        min_distance = float('inf')
        
        for visual_ts in self.visual_timestamps:
            if visual_ts.video_name == video_name:
                distance = abs(visual_ts.seconds - mid_time)
                if distance < min_distance:
                    min_distance = distance
                    best_match = visual_ts
        
        return best_match.image_name if best_match else None
    
    def generate_rich_text(self, video_name: str, subtitle_file: str) -> str:
        """生成富文本格式输出"""
        # 解析字幕文件
        self.subtitle_entries = self.parse_srt_file(subtitle_file)
        
        # 解析视觉时间戳
        self.visual_timestamps = self.parse_visual_index(VISUAL_INDEX_FILE)
        
        # 生成富文本
        rich_text = f"""---
Video_Title: {video_name}
---\n\n"""
        
        for entry in self.subtitle_entries:
            # 找到匹配的图片
            matching_image = self.find_matching_image(entry, video_name)
            
            # 格式化时间戳
            start_time = self._seconds_to_time_str(entry.start_seconds)
            end_time = self._seconds_to_time_str(entry.end_seconds)
            
            rich_text += f"""### 时间段: {start_time} - {end_time}
- 当前字幕：{entry.text}
- 对应图片：{matching_image if matching_image else '未找到匹配图片'}\n\n"""
        
        return rich_text
    
    def _seconds_to_time_str(self, seconds: float) -> str:
        """将秒数转换为时间字符串格式"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    
    def process_video(self, video_name: str) -> bool:
        """处理单个视频的字幕对齐"""
        # 构建字幕文件路径
        subtitle_file = os.path.join(SUBTITLE_DIR, f"{video_name}.srt")
        
        if not os.path.exists(subtitle_file):
            print(f"字幕文件不存在: {subtitle_file}")
            return False
        
        print(f"正在处理视频: {video_name}")
        print(f"字幕文件: {subtitle_file}")
        
        # 生成富文本
        rich_text = self.generate_rich_text(video_name, subtitle_file)
        
        # 保存输出文件
        output_file = os.path.join(OUTPUT_DIR, f"{video_name}_aligned.md")
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(rich_text)
        
        print(f"对齐结果已保存到: {output_file}")
        return True
    
    def process_all_videos(self):
        """处理所有匹配的视频"""
        if not os.path.exists(SUBTITLE_DIR):
            print(f"字幕目录不存在: {SUBTITLE_DIR}")
            return
        
        if not os.path.exists(VISUAL_INDEX_FILE):
            print(f"视觉时间戳索引文件不存在: {VISUAL_INDEX_FILE}")
            return
        
        # 获取所有字幕文件
        subtitle_files = [f for f in os.listdir(SUBTITLE_DIR) if f.endswith('.srt')]
        
        if not subtitle_files:
            print("未找到字幕文件")
            return
        
        print(f"找到 {len(subtitle_files)} 个字幕文件")
        
        processed_count = 0
        for subtitle_file in subtitle_files:
            video_name = subtitle_file[:-4]  # 移除.srt扩展名
            if self.process_video(video_name):
                processed_count += 1
        
        print(f"\n处理完成！成功处理 {processed_count} 个视频")

def main():
    """主函数"""
    processor = SubtitleAlignmentProcessor()
    
    print("B站视频字幕与视觉时间戳对齐融合工具")
    print("=" * 50)
    
    # 处理所有视频
    processor.process_all_videos()

if __name__ == "__main__":
    main()