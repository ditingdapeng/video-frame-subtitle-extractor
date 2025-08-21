# 🎬 Video Frame & Subtitle Extractor

A Python toolkit for extracting key frames from videos and aligning them with subtitles to create multimodal learning materials. Transform single-modal text learning into rich visual-textual fusion content.

视频帧提取与字幕融合工具 - 将视频关键帧与字幕智能对齐，升级传统文本学习为多模态融合学习体验。

## 功能描述

这是一套流水线式的Python脚本，用于处理视频内容，实现以下核心功能：
1. **视频帧提取**：自动扫描视频文件夹中的所有视频文件，从每个视频中提取关键帧（每150帧提取一张，约5秒一张）
2. **智能去重**：使用SSIM算法对提取的图片进行智能去重处理，保留最有价值的视觉内容（直接删除重复图片）
3. **时间戳索引**：生成完整时间戳索引文档，记录每张去重后图片对应的视频时间点
4. **字幕融合**：将字幕与视觉时间戳对齐融合，生成富文本格式的多模态学习内容
5. **多模态升级**：从传统的单一文本学习升级为视觉-文本融合的沉浸式学习体验

**核心价值**：提取视频为图片 + 图片融合字幕 = 多模态学习材料

## 目录结构

```
/Users/dapeng/Code/py/
├── code/                          # 脚本代码目录
│   ├── video_frame_processor.py   # 主处理脚本（集成所有功能）
│   └── subtitle_alignment.py      # 字幕对齐脚本（数据融合功能）
├── video/                         # 输入视频文件夹
│   └── *.mp4                     # 视频文件
├── subtitle/                      # 字幕文件夹
│   └── *.srt                     # 字幕文件（与视频同名）
├── output/                        # 输出目录
│   ├── [视频名称]/                # 每个视频的去重图片
│   ├── complete_timestamp_index.txt # 完整时间戳索引文档
│   └── [视频名称]_aligned.md      # 字幕对齐后的富文本文档
├── README.md                      # 使用说明
└── requirements.txt               # 依赖包列表
```

## 安装依赖

在运行脚本前，请先安装所需的Python依赖包：

```bash
cd /Users/dapeng/Code/py
pip install -r requirements.txt
```

## 使用方法

### 步骤1：视频帧提取和去重

1. 将要处理的视频文件放入 `/Users/dapeng/Code/py/video/` 目录
2. 运行处理脚本：

```bash
cd /Users/dapeng/Code/py/code
python video_frame_processor.py
```

脚本会自动完成所有处理步骤，包括帧提取、去重和索引生成。

### 步骤2：字幕对齐融合（可选）

如果有对应的字幕文件，可以进行数据对齐与融合：

1. 将字幕文件（.srt格式）放入 `/Users/dapeng/Code/py/subtitle/` 目录
2. 确保字幕文件名与视频文件名完全一致（除扩展名外）
3. 运行字幕对齐脚本：

```bash
cd /Users/dapeng/Code/py/code
python subtitle_alignment.py
```

脚本会自动匹配字幕时间戳与视觉时间戳，生成富文本格式的学习笔记。

## 输出说明

### 图片输出
- 去重后的图片保存在 `/Users/dapeng/Code/py/output/[视频名称]/` 目录下
- 图片命名格式：`1.png`, `2.png`, `3.png` 等
- 重复图片会被直接删除，节省存储空间

### 时间戳索引
索引文档 `complete_timestamp_index.txt` 格式如下：
```
- 视频名称: 00:00:10: 1.png
- 视频名称: 00:01:14: 2.png
- 视频名称: 00:03:45: 3.png
```

索引文件记录了每张去重后图片对应的视频时间点，便于快速定位。

### 字幕对齐富文本
字幕对齐后生成的 `[视频名称]_aligned.md` 文件格式如下：
```markdown
---
Video_Title: 视频名称
---

### 时间段: 00:01:15 - 00:01:28
- 当前字幕：欢迎来到dpi
- 对应图片：1.png

### 时间段: 00:01:28 - 00:01:35
- 当前字幕：与databricks合作构建和优化getic应用
- 对应图片：2.png
```

这种格式将字幕内容与对应的视觉图片进行了精确匹配，便于学习和复习。

## 配置参数

可以在脚本中修改以下参数：
- `FRAME_SKIP = 30`：每30帧提取一张图片
- `SSIM_THRESHOLD = 0.9`：图片相似度阈值（0-1，越高越严格）

## 支持的视频格式

- .mp4
- .avi
- .mov
- .mkv
- .flv
- .wmv

## 注意事项

1. 确保视频文件夹 `/Users/dapeng/Code/py/video/` 存在且包含视频文件
2. 脚本会自动创建输出目录
3. 重复的图片会被直接删除，如需备份请提前手动复制原视频文件
4. 处理大量视频时可能需要较长时间，请耐心等待
5. 去重算法采用智能比较策略，既保证去重效果又提高处理速度

## 技术实现

### 1. 视频帧提取技术

**核心思路**：由于视频的帧率通常为25帧/秒或30帧/秒，没有必要保留所有帧，采用跳帧保存策略。

**实际实现**：
```python
# 获取视频信息
fps = cap.get(cv2.CAP_PROP_FPS)
total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

# 跳帧提取策略
while success and frame_count <= total_frames:
    success, frame = cap.read()
    
    if success and frame_count % FRAME_SKIP == 0:  # 每150帧保存一张
        frame_number = int(frame_count / FRAME_SKIP)
        frame_filename = f"{frame_number}.png"
        cv2.imwrite(frame_path, frame)
```

**技术特点**：
- 使用 `cap.get(cv2.CAP_PROP_FPS)` 获取视频帧率
- 支持不同像素尺寸的视频（解决了参考代码中1920*1080限制的问题）
- 自动处理视频文件夹中的所有视频文件

### 2. 智能图片去重算法

**核心思路**：基于SSIM（结构相似性）算法进行图片去重，保留第一张作为基准，后续图片与基准比较。

**算法流程**：
1. 读取第一张图片作为基准A
2. 读取下一张图片B，与A进行SSIM比较
3. 如果相似度 > 阈值，删除B；否则B成为新的基准A
4. 重复步骤2-3直到处理完所有图片

**实际实现**：
```python
def deduplicate_images(video_name, frames_info, output_dir):
    unique_frames = [frames_info[0]]  # 保留第一帧作为A
    current_base_frame = frames_info[0]  # 当前基准帧A
    
    for i in range(1, len(frames_info)):
        current_frame = frames_info[i]  # 当前处理的帧B
        
        # B与A进行比较
        if compare_images(current_base_frame['path'], current_frame['path']):
            # 相似度大于阈值，删除B
            os.remove(current_frame['path'])
        else:
            # 不相似，把B给A，保留B作为新的基准
            unique_frames.append(current_frame)
            current_base_frame = current_frame  # B变成新的A

def compare_images(img_path1, img_path2):
    img1 = cv2.imread(img_path1)
    img2 = cv2.imread(img_path2)
    
    # 检查图片尺寸是否一致
    if img1.shape != img2.shape:
        return False
    
    # 计算SSIM相似度
    ssim_value = ssim(img1, img2, multichannel=True, channel_axis=-1)
    return ssim_value > SSIM_THRESHOLD  # 默认0.9
```

**技术优势**：
- 使用SSIM算法比传统像素比较更准确
- 支持不同尺寸图片的智能处理
- 直接删除重复图片，节省存储空间
- 实时显示去重进度和统计信息

### 3. 时间戳索引生成

**核心思路**：将图片处理为 "-key1: key2: value" 格式，key1是视频名称，key2是时间戳，value是图片文件名。

**实际实现**：
```python
def format_timestamp(seconds):
    """将秒数转换为 HH:MM:SS 格式"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"

# 在帧提取过程中计算时间戳
timestamp_seconds = frame_count / fps
timestamp = format_timestamp(timestamp_seconds)

# 生成索引格式
f.write(f"- {video_name}: {timestamp}: {filename}\n")
```

**输出格式示例**：
```
- 吴恩达DSPy课程: 00:00:05: 1.png
- 吴恩达DSPy课程: 00:00:10: 2.png
- 吴恩达DSPy课程: 00:00:15: 3.png
```

### 4. 技术栈总结

- **OpenCV**：视频处理和帧提取
- **scikit-image**：SSIM算法进行图片相似度比较
- **Python标准库**：文件操作、时间戳处理
- **优化策略**：基于参考代码改进，支持不同尺寸视频帧，完整错误处理和进度显示