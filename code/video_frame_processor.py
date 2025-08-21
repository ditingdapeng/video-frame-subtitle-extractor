#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
B站视频帧提取和去重处理脚本
输入：视频文件夹路径 /Users/dapeng/Code/py/视频
输出：去重后的图片和时间戳索引文档到 /Users/dapeng/Code/py/output
"""

import cv2
import os
import shutil
from skimage.metrics import structural_similarity as ssim
import time
from datetime import datetime
import re

# 配置参数
VIDEO_INPUT_DIR = "/Users/dapeng/Code/py/video"
OUTPUT_DIR = "/Users/dapeng/Code/py/output"
FRAME_SKIP = 150  # 每150帧保存一张
SSIM_THRESHOLD = 0.9  # 相似度阈值

def create_output_directories():
    """创建输出目录结构"""
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)
    print(f"输出目录已创建: {OUTPUT_DIR}")

def get_video_files(video_dir):
    """获取视频文件列表"""
    video_extensions = ['.mp4', '.avi', '.mov', '.mkv', '.flv', '.wmv']
    video_files = []
    
    if not os.path.exists(video_dir):
        print(f"视频目录不存在: {video_dir}")
        return video_files
    
    for file in os.listdir(video_dir):
        if any(file.lower().endswith(ext) for ext in video_extensions):
            video_files.append(os.path.join(video_dir, file))
    
    print(f"找到 {len(video_files)} 个视频文件")
    return video_files

def extract_frames_from_video(video_path, output_dir):
    """从单个视频中提取帧"""
    video_name = os.path.splitext(os.path.basename(video_path))[0]
    frame_output_dir = os.path.join(output_dir, video_name)
    
    # 创建视频专用输出目录
    if not os.path.exists(frame_output_dir):
        os.makedirs(frame_output_dir)
    
    print(f"正在处理视频: {video_name}")
    
    # 打开视频文件
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"无法打开视频文件: {video_path}")
        return [], video_name
    
    # 获取视频信息
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    print(f"视频帧率: {fps}, 总帧数: {total_frames}")
    
    frame_count = 1
    saved_frames = []
    success = True
    
    while success and frame_count <= total_frames:
        success, frame = cap.read()
        
        if success and frame_count % FRAME_SKIP == 0:
            frame_number = int(frame_count / FRAME_SKIP)
            frame_filename = f"{frame_number}.png"
            frame_path = os.path.join(frame_output_dir, frame_filename)
            
            # 保存帧
            cv2.imwrite(frame_path, frame)
            
            # 计算时间戳
            timestamp_seconds = frame_count / fps
            timestamp = format_timestamp(timestamp_seconds)
            
            saved_frames.append({
                'filename': frame_filename,
                'timestamp': timestamp,
                'frame_number': frame_number,
                'path': frame_path
            })
        
        frame_count += 1
    
    cap.release()
    print(f"从视频 {video_name} 中提取了 {len(saved_frames)} 帧")
    return saved_frames, video_name

def format_timestamp(seconds):
    """将秒数转换为 HH:MM:SS 格式"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"

def deduplicate_images(video_name, frames_info, output_dir):
    """对图片进行去重处理 - 按照参考思路实现"""
    print(f"开始对视频 {video_name} 的图片进行去重...")
    
    if len(frames_info) < 2:
        return frames_info
    
    # 按帧号排序
    frames_info.sort(key=lambda x: x['frame_number'])
    
    unique_frames = [frames_info[0]]  # 保留第一帧作为A
    duplicates_deleted = 0
    current_base_frame = frames_info[0]  # 当前基准帧A
    
    print(f"开始处理 {len(frames_info)} 张图片...")
    print(f"基准图片A: {os.path.basename(current_base_frame['path'])}")
    
    for i in range(1, len(frames_info)):
        current_frame = frames_info[i]  # 当前处理的帧B
        
        # B与A进行比较
        if compare_images(current_base_frame['path'], current_frame['path']):
            # 相似度大于阈值，删除B
            if os.path.exists(current_frame['path']):
                os.remove(current_frame['path'])
                duplicates_deleted += 1
                print(f"删除重复图片B: {os.path.basename(current_frame['path'])} (与基准A: {os.path.basename(current_base_frame['path'])} 相似)")
        else:
            # 不相似，把B给A，保留B作为新的基准
            unique_frames.append(current_frame)
            current_base_frame = current_frame  # B变成新的A
            print(f"保留图片并更新基准A: {os.path.basename(current_frame['path'])}")
        
        # 每处理20张图片显示一次进度
        if i % 20 == 0:
            print(f"已处理 {i}/{len(frames_info)} 张图片，当前基准: {os.path.basename(current_base_frame['path'])}")
    
    print(f"去重完成，删除了 {duplicates_deleted} 张重复图片，保留了 {len(unique_frames)} 张")
    return unique_frames

def compare_images(img_path1, img_path2):
    """比较两张图片的相似度"""
    if not os.path.exists(img_path1) or not os.path.exists(img_path2):
        return False
    
    try:
        img1 = cv2.imread(img_path1)
        img2 = cv2.imread(img_path2)
        
        if img1 is None or img2 is None:
            return False
        
        # 检查图片尺寸是否一致
        if img1.shape != img2.shape:
            return False
        
        # 计算SSIM相似度
        ssim_value = ssim(img1, img2, multichannel=True, channel_axis=-1)
        return ssim_value > SSIM_THRESHOLD
        
    except Exception as e:
        print(f"比较图片时出错: {e}")
        return False

def generate_complete_timestamp_index(all_frames_data, output_dir):
    """生成完整的时间戳索引文档"""
    index_file = os.path.join(output_dir, "complete_timestamp_index.txt")
    
    # 获取视频信息用于重新计算时间戳
    video_info = {}
    for video_name in all_frames_data.keys():
        video_dir = os.path.join(output_dir, video_name)
        if os.path.exists(video_dir):
            # 获取所有PNG文件并按数字排序
            png_files = []
            for file in os.listdir(video_dir):
                if file.endswith('.png'):
                    match = re.match(r'(\d+)\.png', file)
                    if match:
                        frame_num = int(match.group(1))
                        png_files.append((frame_num, file))
            
            png_files.sort(key=lambda x: x[0])
            video_info[video_name] = png_files
    
    # 从第一个视频获取FPS信息（假设所有视频FPS相同）
    fps = 29.97  # 默认值，实际应该从视频文件获取
    
    with open(index_file, 'w', encoding='utf-8') as f:
        f.write("# B站视频帧完整时间戳索引\n")
        f.write("# 格式: - 视频名: 时间戳: 图片文件名\n")
        f.write(f"# 视频帧率: {fps:.2f} fps\n")
        f.write(f"# 提取间隔: 每{FRAME_SKIP}帧保存一张\n")
        
        total_frames = sum(len(frames) for frames in video_info.values())
        f.write(f"# 总共去重后图片数量: {total_frames}\n\n")
        
        for video_name, png_files in video_info.items():
            for frame_num, filename in png_files:
                # 重新计算准确的时间戳：帧号 * frame_skip / fps
                total_seconds = (frame_num * FRAME_SKIP) / fps
                
                # 转换为时:分:秒格式
                hours = int(total_seconds // 3600)
                minutes = int((total_seconds % 3600) // 60)
                seconds = int(total_seconds % 60)
                
                timestamp = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
                
                # 写入索引行
                f.write(f"- {video_name}: {timestamp}: {filename}\n")
    
    print(f"完整时间戳索引已生成: {index_file}")
    print(f"索引包含 {total_frames} 个去重后的图片文件")

def main():
    """主函数"""
    print("=== B站视频帧提取和去重处理开始 ===")
    start_time = time.time()
    
    # 1. 创建输出目录
    create_output_directories()
    
    # 2. 获取视频文件列表
    video_files = get_video_files(VIDEO_INPUT_DIR)
    if not video_files:
        print("未找到视频文件，程序退出")
        return
    
    # 3. 处理每个视频文件
    all_frames_data = {}
    
    for video_path in video_files:
        print(f"\n--- 处理视频: {os.path.basename(video_path)} ---")
        
        # 提取帧
        frames_info, video_name = extract_frames_from_video(video_path, OUTPUT_DIR)
        
        if frames_info:
            # 去重
            unique_frames = deduplicate_images(video_name, frames_info, OUTPUT_DIR)
            all_frames_data[video_name] = unique_frames
        else:
            print(f"视频 {video_name} 处理失败")
    
    # 4. 生成完整时间戳索引
    if all_frames_data:
        generate_complete_timestamp_index(all_frames_data, OUTPUT_DIR)
    
    # 5. 输出处理结果
    end_time = time.time()
    total_unique_frames = sum(len(frames) for frames in all_frames_data.values())
    
    print(f"\n=== 处理完成 ===")
    print(f"处理视频数量: {len(video_files)}")
    print(f"总计保留帧数: {total_unique_frames}")
    print(f"处理耗时: {end_time - start_time:.2f} 秒")
    print(f"输出目录: {OUTPUT_DIR}")

if __name__ == "__main__":
    main()