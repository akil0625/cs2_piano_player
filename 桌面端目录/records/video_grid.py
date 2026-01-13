import subprocess
import json
import os
import time
from pathlib import Path
from typing import List, Optional, Tuple
import argparse

class VideoGridCreator:
    """视频网格创建器（4宫格）"""
    
    def __init__(self, use_gpu: bool = True, debug: bool = False):
        """
        初始化
        
        Args:
            use_gpu: 是否使用GPU加速
            debug: 是否显示调试信息
        """
        self.use_gpu = use_gpu
        self.debug = debug
        
    def _run_ffprobe(self, cmd: List[str]) -> dict:
        """运行ffprobe命令并返回JSON结果"""
        try:
            result = subprocess.run(
                cmd, 
                capture_output=True, 
                text=True, 
                check=True,
                encoding='utf-8',
                errors='ignore'
            )
            return json.loads(result.stdout)
        except (subprocess.CalledProcessError, json.JSONDecodeError) as e:
            print(f"ffprobe错误: {e}")
            return {}
    
    def get_video_info(self, filepath: str) -> dict:
        """
        获取视频的详细信息
        
        Returns:
            dict: 包含duration, fps_str, has_audio等信息
        """
        if not os.path.exists(filepath):
            return {
                'exists': False,
                'duration': 0,
                'fps_str': '60/1',
                'has_audio': False,
                'width': 0,
                'height': 0
            }
        
        cmd = [
            'ffprobe', '-v', 'quiet',
            '-print_format', 'json',
            '-show_streams', '-show_format',
            '-show_entries', 'stream=codec_type,r_frame_rate,width,height',
            filepath
        ]
        
        info = self._run_ffprobe(cmd)
        
        if not info:
            return {
                'exists': True,
                'duration': 3600,
                'fps_str': '60/1',
                'has_audio': False,
                'width': 1920,
                'height': 1080
            }
        
        # 获取时长
        duration = float(info.get('format', {}).get('duration', 3600))
        
        # 获取视频流信息
        video_stream = next(
            (s for s in info.get('streams', []) if s.get('codec_type') == 'video'),
            None
        )
        
        if video_stream:
            fps_str = video_stream.get('r_frame_rate', '60/1')
            width = int(video_stream.get('width', 1920))
            height = int(video_stream.get('height', 1080))
        else:
            fps_str = '60/1'
            width = 1920
            height = 1080
        
        # 检查是否有音频流
        has_audio = any(
            s.get('codec_type') == 'audio' 
            for s in info.get('streams', [])
        )
        
        return {
            'exists': True,
            'duration': duration,
            'fps_str': fps_str,
            'has_audio': has_audio,
            'width': width,
            'height': height
        }
    
    def generate_command(self, input_files: List[Optional[str]], output_file: str) -> List[str]:
        """
        生成FFmpeg命令
        
        Args:
            input_files: 4个输入文件路径（可以为None或空字符串）
            output_file: 输出文件路径
            
        Returns:
            List[str]: FFmpeg命令列表
        """
        # 确保有4个位置
        while len(input_files) < 4:
            input_files.append(None)
        input_files = input_files[:4]
        
        # 1. 收集视频信息
        video_info = []
        valid_videos = []
        max_duration = 0
        
        for i, filepath in enumerate(input_files):
            if filepath and os.path.exists(filepath):
                info = self.get_video_info(filepath)
                if info['exists']:
                    video_info.append({
                        'position': i,          # 0:左上, 1:右上, 2:左下, 3:右下
                        'filepath': filepath,
                        'duration': info['duration'],
                        'fps_str': info['fps_str'],
                        'has_audio': info['has_audio']
                    })
                    valid_videos.append(filepath)
                    max_duration = max(max_duration, info['duration'])
        
        if not valid_videos:
            raise ValueError("没有有效的输入视频文件")
        
        # 使用最长视频的时长作为背景时长
        bg_duration = max_duration
        
        # 2. 构建基础命令
        cmd = ["ffmpeg", "-y"]  # -y 覆盖输出文件
        
        if self.use_gpu:
            cmd.extend(["-hwaccel", "cuda"])
        
        # 3. 添加输入文件
        input_index_map = {}  # 位置 -> ffmpeg输入索引
        current_index = 0
        
        for i, filepath in enumerate(input_files):
            if filepath and os.path.exists(filepath):
                cmd.extend(["-i", f'"{filepath}"'])  # 加引号支持空格路径
                input_index_map[i] = current_index
                current_index += 1
        
        # 4. 构建filter_complex
        filter_parts = []
        
        # 4.1 创建黑色背景（使用第一个有效视频的帧率）
        first_fps = video_info[0]['fps_str'] if video_info else '60/1'
        filter_parts.append(
            f"color=0x000000:1920x1080:r={first_fps}:d={bg_duration}[bg]"
        )
        
        # 4.2 处理每个视频
        for info in video_info:
            pos = info['position']
            ffmpeg_idx = input_index_map[pos]
            
            # 核心修改：使用tpad在视频结束后填充黑色帧
            # 而不是让overlay的shortest=1截断整个滤镜链
            filter_parts.append(
                f"[{ffmpeg_idx}:v]"
                f"scale=960:540:force_original_aspect_ratio=decrease,"
                f"pad=960:540:(ow-iw)/2:(oh-ih)/2,"
                f"setsar=1,"  # 设置样本纵横比为1:1，避免变形
                f"tpad=stop=-1:stop_mode=clone:stop_duration={bg_duration}[v{pos}]"
                # tpad参数说明：
                # stop=-1: 在视频末尾添加填充
                # stop_mode=clone: 克隆最后一帧作为填充
                # stop_duration: 填充到总时长达到bg_duration
            )
        
        # 4.3 定义四个位置坐标
        positions = [
            (0, 0),      # 左上 (0)
            (960, 0),    # 右上 (1)
            (0, 540),    # 左下 (2)
            (960, 540)   # 右下 (3)
        ]
        
        # 4.4 构建overlay链 - 关键修改：去掉shortest=1
        current_stream = "[bg]"
        temp_count = 1
        
        # 按位置顺序处理（0→1→2→3）
        for pos in range(4):
            # 检查这个位置是否有视频
            has_video = any(info['position'] == pos for info in video_info)
            
            if has_video:
                x, y = positions[pos]
                
                if temp_count == 1:
                    # 第一次overlay
                    filter_parts.append(
                        f"{current_stream}[v{pos}]"
                        f"overlay={x}:{y}"  # 去掉shortest=1
                        f"[tmp1]"
                    )
                    current_stream = "[tmp1]"
                elif temp_count == 2:
                    filter_parts.append(
                        f"{current_stream}[v{pos}]"
                        f"overlay={x}:{y}"  # 去掉shortest=1
                        f"[tmp2]"
                    )
                    current_stream = "[tmp2]"
                elif temp_count == 3:
                    filter_parts.append(
                        f"{current_stream}[v{pos}]"
                        f"overlay={x}:{y}"  # 去掉shortest=1
                        f"[tmp3]"
                    )
                    current_stream = "[tmp3]"
                else:  # temp_count == 4
                    filter_parts.append(
                        f"{current_stream}[v{pos}]"
                        f"overlay={x}:{y}"  # 去掉shortest=1
                        f"[v]"
                    )
                    current_stream = "[v]"
                
                temp_count += 1
        
        # 4.5 如果最后没有命名为[v]，添加copy
        if current_stream != "[v]":
            filter_parts.append(f"{current_stream}copy[v]")
        
        
        # 4.6 处理音频 - 关键修改：统一分权为1/4
        audio_streams = []
        for info in video_info:
            if info['has_audio']:
                ffmpeg_idx = input_index_map[info['position']]
                # 为每个音频流先应用音量调整
                filter_parts.append(
                    f"[{ffmpeg_idx}:a]volume=0.25"  # 1/4音量
                    f"[a{info['position']}]"
                )
                audio_streams.append(f"[a{info['position']}]")
        

        filter_parts.append(
            f"{''.join(audio_streams)}"
            f"amix=inputs={len(audio_streams)}:duration=longest:normalize=0"
            f"[a]"
        )
        has_audio = True

        
        # 5. 组合filter_complex
        filter_complex = "; ".join(filter_parts)
        cmd.extend(["-filter_complex", filter_complex])
        
        # 6. 输出设置
        cmd.extend(["-map", "[v]"])
        if has_audio:
            cmd.extend(["-map", "[a]"])
        
        # 视频编码设置
        cmd.extend([
            "-c:v", "h264_nvenc" if self.use_gpu else "libx264",
            "-preset", "fast",
            "-b:v", "8000k",
            "-maxrate", "10000k",
            "-bufsize", "16000k",
            "-g", "60",  # GOP大小
            "-rc", "vbr",
            "-qmin", "18",
            "-qmax", "28",
        ])
        
        # 音频编码设置
        if has_audio:
            cmd.extend([
                "-c:a", "aac",
                "-b:a", "320k",
                "-ac", "2",  # 立体声
            ])
        else:
            # 如果没有音频，添加静音轨道
            cmd.extend([
                "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo:duration=0.1",
                "-c:a", "aac",
                "-b:a", "320k",
                "-ac", "2",
                "-shortest"
            ])
            # 需要重新映射音频
            # 这里简化处理，如果需要更复杂的无音频处理，可以进一步修改
        
        # 元数据设置
        cmd.extend([
            "-movflags", "+faststart",  # 流式播放优化
            "-flags", "+global_header",
        ])
        
        # 设置输出时长（确保不会超过背景时长）
        cmd.extend(["-t", str(bg_duration)])
        
        # 输出文件
        cmd.append(f'"{output_file}"')
        
        return cmd
    
    def execute(self, input_files: List[Optional[str]], output_file: str) -> Tuple[bool, str]:
        """
        执行视频合成
        
        Returns:
            Tuple[bool, str]: (是否成功, 消息)
        """
        start_time = time.time()
        
        try:
            # 生成命令
            cmd_list = self.generate_command(input_files, output_file)
            
            # 转换为字符串（为了调试显示）
            cmd_str = " ".join(cmd_list)
            
            if self.debug:
                print("=" * 80)
                print("FFmpeg命令:")
                print(cmd_str)
                print("=" * 80)
            
            # 执行命令（注意：需要去掉命令中的额外引号）
            # 因为subprocess.run会自动处理参数引用
            clean_cmd = []
            for part in cmd_list:
                # 移除我们在生成时添加的额外引号
                if part.startswith('"') and part.endswith('"'):
                    clean_cmd.append(part[1:-1])
                else:
                    clean_cmd.append(part)
            
            # 执行
            result = subprocess.run(
                clean_cmd,
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='ignore'
            )
            
            elapsed = time.time() - start_time
            
            if result.returncode == 0:
                # 验证输出文件
                if os.path.exists(output_file):
                    output_info = self.get_video_info(output_file)
                    output_duration = output_info.get('duration', 0)
                    
                    # 收集输入视频中最长的时长
                    max_duration = 0
                    for filepath in input_files:
                        if filepath and os.path.exists(filepath):
                            info = self.get_video_info(filepath)
                            max_duration = max(max_duration, info.get('duration', 0))
                    
                    return True, (f"合成成功！耗时: {elapsed:.2f}秒\n"
                                  f"输出时长: {output_duration:.2f}秒 (最长输入: {max_duration:.2f}秒)")
                else:
                    return True, f"合成成功！耗时: {elapsed:.2f}秒\n警告：输出文件未找到"
            else:
                error_msg = f"合成失败！\n"
                error_msg += f"返回码: {result.returncode}\n"
                if result.stderr:
                    # 提取关键错误信息
                    lines = result.stderr.split('\n')
                    error_lines = [line for line in lines if 'error' in line.lower() or 'failed' in line.lower()]
                    if error_lines:
                        error_msg += "错误信息:\n" + "\n".join(error_lines[-5:])  # 最后5个错误
                return False, error_msg
                
        except Exception as e:
            elapsed = time.time() - start_time
            return False, f"执行异常: {str(e)}\n耗时: {elapsed:.2f}秒"
    
    def preview_layout(self, input_files: List[Optional[str]]) -> str:
        """预览布局"""
        layout = ["□", "□", "□", "□"]  # 空位置
        
        for i, filepath in enumerate(input_files[:4]):
            if filepath and os.path.exists(filepath):
                layout[i] = "■"  # 有视频
        
        # 获取每个视频的时长
        durations = []
        for filepath in input_files[:4]:
            if filepath and os.path.exists(filepath):
                info = self.get_video_info(filepath)
                durations.append(f"{info['duration']:.1f}s")
            else:
                durations.append("(空)")
        
        return f"""
        布局预览 (4宫格):
        ┌─────────────┬─────────────┐
        │   {layout[0]} 左上      │   {layout[1]} 右上      │
        │  {durations[0]:<10} │  {durations[1]:<10} │
        ├─────────────┼─────────────┤
        │   {layout[2]} 左下      │   {layout[3]} 右下      │
        │  {durations[2]:<10} │  {durations[3]:<10} │
        └─────────────┴─────────────┘
        最长视频: {max([float(d[:-1]) for d in durations if d != '(空)'] or [0]):.1f}秒
        """


def main():
    """主函数"""
    # 解析参数
    parser = argparse.ArgumentParser(description="视频4宫格合成工具")
    parser.add_argument("-i", "--input", nargs="+", help="输入视频文件路径（按左上、右上、左下、右下顺序）", required=True)
    parser.add_argument("-o", "--output", default="output_grid.mkv", help="输出视频文件路径")
    parser.add_argument("--cpu", action="store_true", help="使用CPU编码（默认使用GPU）")
    parser.add_argument("--debug", action="store_true", help="开启调试模式")
    args = parser.parse_args()
    
    # 处理空输入（将"empty"替换为空字符串）
    input_files = []
    for filepath in args.input[:4]:  # 只取前4个
        if filepath.lower() == "empty" or filepath == "":
            input_files.append("")
        else:
            input_files.append(filepath)
    
    # 补足到4个
    while len(input_files) < 4:
        input_files.append("")
    
    # 执行合成
    creator = VideoGridCreator(use_gpu=not args.cpu, debug=args.debug)
    
    # 预览布局
    print(creator.preview_layout(input_files))
    
    success, message = creator.execute(input_files, args.output)
    print(message)
    
    if success and os.path.exists(args.output):
        size = os.path.getsize(args.output) / (1024 * 1024)  # MB
        print(f"输出文件: {args.output}")
        print(f"文件大小: {size:.2f} MB")


if __name__ == "__main__":
    main()