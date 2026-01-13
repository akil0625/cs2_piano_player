import subprocess
import cv2

def find_feature_frame_with_template(templatepath,video_path,search_x1,search_y1,search_x2,search_y2, match_threshold=0.8, debug=False):
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError(f"无法打开视频: {video_path}")
    
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    template = cv2.imread(templatepath, cv2.IMREAD_COLOR)
    if template is None:
        raise ValueError(f"无法加载模板图片: {templatepath}")

    print(f"搜索区域: ({search_x1}, {search_y1}) 到 ({search_x2}, {search_y2})")
    
    target_frame = -1
    match_scores = []
    frame_idx = 0

    found_flag = False
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # 只在搜索区域内匹配
        search_region = frame[search_y1:search_y2, search_x1:search_x2]
        


        # 模板匹配
        result = cv2.matchTemplate(search_region, template, cv2.TM_CCOEFF_NORMED)
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
        
        match_scores.append(max_val)
        
        # 判断是否匹配成功
        if max_val >= match_threshold:
            found_flag = True # 找到后先标记找到，继续跟踪丢失时的帧索引
            target_frame = frame_idx + 1
            
        else: # 检测找到之后丢失的帧
            if found_flag == True:
                print(f"第 {frame_idx} 帧为匹配帧")
                target_frame = frame_idx
                break

        
        # 进度显示
        if frame_idx % 100 == 0:
            print(f"处理中... 帧 {frame_idx}/{total_frames}, 当前匹配分数: {max_val:.3f}")
        
        frame_idx += 1
    
    cap.release()
    
    return target_frame, fps

def cut_video(video_path, output_path, start_frame, fps, codec='copy'):
        if start_frame <= 0:
            print("开始帧为0或负数，不进行剪辑，直接复制流,从第0帧开始")
            cmd = [
                'ffmpeg',
                '-i', video_path,
                '-c', 'copy',
                '-avoid_negative_ts', 'make_zero',
                '-y',  # 覆盖输出文件
                output_path
            ]
            subprocess.run(cmd, check=True, capture_output=True, text=True)
            return
        
        start_time = start_frame / fps
        
        if codec == 'copy':
            # 直接复制流（快速，但可能有时序问题）
            cmd = [
                'ffmpeg',
                '-i', video_path,
                '-ss', str(start_time),
                '-c', 'copy',
                '-avoid_negative_ts', 'make_zero',
                '-y',  # 覆盖输出文件
                output_path
            ]
        else:
            # 重新编码（兼容性好）
            cmd = [
                'ffmpeg',
                '-i', video_path,
                '-ss', str(start_time),
                '-c:v', 'libx264',
                '-c:a', 'aac',
                '-preset', 'medium',
                '-crf', '23',
                '-y',
                output_path
            ]
        
        try:
            subprocess.run(cmd, check=True, capture_output=True, text=True)
            print(f"视频已保存到: {output_path}")
        except subprocess.CalledProcessError as e:
            print(f"剪辑失败: {e.stderr}")
            raise




if __name__ == "__main__":
    video_path = "D:\\records\\tmp.mkv"
    frame_index, fps = find_feature_frame_with_template("D:\\records\\feature.png",video_path,898, 0,1119, 184)
    cut_video(video_path, "D:\\records\\output.mkv", frame_index, fps,"libx264")#frame_index
    


    
