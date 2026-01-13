import winrm
import time


class RemoteWindowsController:
    def __init__(self, ip='192.168.137.1', username='akil6', password='a987654321444', transport='ntlm'):
        """
        初始化远程连接
        
        Args:
            ip: 远程电脑IP地址
            username: 用户名
            password: 密码
            transport: 认证方式，默认ntlm
        """
        self.ip = ip
        self.username = username
        self.current_dir = "C:\\"  # 默认当前目录
        
        try:
            self.session = winrm.Session(
                ip,
                auth=(username, password),
                transport=transport
            )
            # 测试连接
            test_result = self.session.run_ps('echo "Connection Test"')
            if test_result.status_code == 0:
                print(f"✅ 成功连接到远程主机: {ip}")
            else:
                print(f"❌ 连接测试失败")
                
        except Exception as e:
            print(f"❌ 连接远程主机失败: {e}")
            raise
    
    def change_directory(self, target_dir):
        """
        切换到目标目录
        
        Args:
            target_dir: 目标目录路径
        """
        try:
            # 检查目录是否存在
            check_cmd = f'if (Test-Path "{target_dir}") {{ echo "exists" }} else {{ echo "not exists" }}'
            result = self.session.run_ps(check_cmd)
            
            if not ("not" in result.std_out.decode('gbk')):
                self.current_dir = target_dir
                print(f"✅ 已切换到目录: {target_dir}")
                return True
            else:
                print(f"❌ 目录不存在: {target_dir}")
                return False
                
        except Exception as e:
            print(f"❌ 切换目录失败: {e}")
            return False
    
    def resize_video(self, input_video, output_video, resolution="48x27", quality="medium"):
        """
        使用ffmpeg缩放视频
        
        Args:
            input_video: 输入视频文件名
            output_video: 输出视频文件名
            resolution: 目标分辨率，格式为"宽x高"，如"48x27"
            quality: 编码质量预设 (ultrafast, superfast, veryfast, faster, fast, medium, slow, slower, veryslow)
        """
        try:
            # 构建完整的文件路径
            input_path = f'{self.current_dir}\\{input_video}'
            output_path = f'{self.current_dir}\\{output_video}'
            
            # 检查输入文件是否存在
            check_file_cmd = f'if (Test-Path "{input_path}") {{ echo "exists" }} else {{ echo "not exists" }}'
            check_result = self.session.run_ps(check_file_cmd)
            
            if "not exists" in check_result.std_out.decode('gbk'):
                print(f"❌ 输入文件不存在: {input_path}")
                return False
            
            # 构建ffmpeg命令
            ffmpeg_cmd = (
                f'ffmpeg -i "{input_path}" '
                f'-vf "scale={resolution}:flags=lanczos" '
                f'-c:v libx264 -crf 23 -preset {quality} '
                f'-c:a copy -y "{output_path}"'
            )
            
            print(f"🔄 开始缩放视频: {input_video} -> {output_video} ({resolution})")
            
            # 执行ffmpeg命令
            result = self.session.run_ps(ffmpeg_cmd)
            
            if result.status_code == 0:
                print(f"✅ 视频缩放完成: {output_video}")
                return True
            else:
                error_msg = result.std_err.decode('gbk') if result.std_err else "未知错误"
                print(f"❌ 视频缩放失败: {error_msg}")
                return False
                
        except Exception as e:
            print(f"❌ 执行视频缩放时发生异常: {e}")
            return False
    def copy_file(self, source_file, destination_file):
        """
        复制文件到指定位置
        
        Args:
            source_file: 源文件名
            destination_file: 目标文件名
        """
        try:
            # 构建完整的文件路径
            source_path = f'{self.current_dir}\\{source_file}'
            dest_path = f'{self.current_dir}\\{destination_file}'
            
            # 检查源文件是否存在
            check_source_cmd = f'if (Test-Path "{source_path}") {{ echo "exists" }} else {{ echo "not exists" }}'
            check_result = self.session.run_ps(check_source_cmd)
            
            if "not exists" in check_result.std_out.decode('gbk'):
                print(f"❌ 源文件不存在: {source_path}")
                return False
            
            # 创建目标目录（如果需要）
            # 使用 PowerShell 的 Split-Path 命令来获取目录部分
            mkdir_cmd = f'$destDir = Split-Path -Path "{dest_path}" -Parent; if ($destDir -and !(Test-Path $destDir)) {{ New-Item -ItemType Directory -Path $destDir -Force }}'
            self.session.run_ps(mkdir_cmd)
            
            # 构建复制命令（使用Copy-Item以保持PowerShell一致性）
            copy_cmd = f'Copy-Item -Path "{source_path}" -Destination "{dest_path}" -Force'
            
            print(f"🔄 开始复制文件: {source_file} -> {destination_file}")
            
            # 执行复制命令
            result = self.session.run_ps(copy_cmd)
            
            if result.status_code == 0:
                print(f"✅ 文件复制完成: {destination_file}")
                return True
            else:
                error_msg = result.std_err.decode('gbk') if result.std_err else "未知错误"
                print(f"❌ 文件复制失败: {error_msg}")
                return False
                
        except Exception as e:
            print(f"❌ 执行文件复制时发生异常: {e}")
            return False
    def resize_video_with_progress(self, input_video, output_video, resolution="48x27"):
        """
        使用进度显示的ffmpeg缩放视频（后台执行）
        """
        try:
            input_path = f'{self.current_dir}\\{input_video}'
            output_path = f'{self.current_dir}\\{output_video}'
            
            # 检查输入文件
            check_file_cmd = f'if (Test-Path "{input_path}") {{ echo "exists" }} else {{ echo "not exists" }}'
            check_result = self.session.run_ps(check_file_cmd)
            
            if "not exists" in check_result.std_out.decode('gbk'):
                print(f"❌ 输入文件不存在: {input_path}")
                return False
            
            # 使用Start-Process在后台执行，避免超时
            ffmpeg_cmd = (
                f'Start-Process -FilePath "ffmpeg" '
                f'-ArgumentList "-i", "{input_path}", '
                f'"-vf", "scale={resolution}:flags=lanczos", '
                f'"-c:v", "libx264", "-crf", "23", '
                f'"-c:a", "copy", "-y", "{output_path}" '
                f'-WindowStyle Hidden -Wait'
            )
            
            print(f"🔄 开始在后台缩放视频: {input_video} -> {output_video}")
            
            # 在后台执行
            result = self.session.run_ps(ffmpeg_cmd)
            
            # 等待一下然后检查输出文件
            time.sleep(2)
            check_output_cmd = f'if (Test-Path "{output_path}") {{ echo "exists" }} else {{ echo "not exists" }}'
            output_result = self.session.run_ps(check_output_cmd)
            
            if "exists" in output_result.std_out.decode('gbk'):
                print(f"✅ 视频缩放完成: {output_video}")
                return True
            else:
                print(f"❌ 视频缩放可能失败，输出文件未生成")
                return False
                
        except Exception as e:
            print(f"❌ 执行视频缩放时发生异常: {e}")
            return False

    def delete_file(self, filename):
        """
        删除指定文件
        Args:
            filename: 要删除的文件名
        """

        try:
            file_path = f'{self.current_dir}\\{filename}'
            # 检查文件是否存在
            check_cmd = f'if (Test-Path "{file_path}") {{ echo "exists" }} else {{ echo "not exists" }}'
            check_result = self.session.run_ps(check_cmd)
            
            if "not exists" in check_result.std_out.decode('gbk'):
                print(f"⚠️ 文件不存在，无需删除: {filename}")
                return True
            
            # 删除文件
            delete_cmd = f'Remove-Item "{file_path}" -Force'
            result = self.session.run_ps(delete_cmd)
            
            if result.status_code == 0:
                print(f"✅ 文件删除成功: {filename}")
                return True
            else:
                error_msg = result.std_err.decode('gbk') if result.std_err else "未知错误"
                print(f"❌ 文件删除失败: {error_msg}")
                return False

        except Exception as e:
            print(f"❌ 删除文件时发生异常: {e}")
            return False

    def list_files(self, pattern="*"):
        """
        列出当前目录下的文件
        
        Args:
            pattern: 文件匹配模式，默认列出所有文件
        """
        try:
            list_cmd = f'Get-ChildItem -Path "{self.current_dir}" -Name {pattern}'
            result = self.session.run_ps(list_cmd)
            
            if result.status_code == 0 and result.std_out:
                files = result.std_out.decode('gbk').strip().split('\r\n')
                print(f"📁 目录 {self.current_dir} 下的文件:")
                for file in files:
                    if file:  # 过滤空行
                        print(f"  - {file}")
                return files
            else:
                print("📁 目录为空或无法访问")
                return []
                
        except Exception as e:
            print(f"❌ 列出文件时发生异常: {e}")
            return []
    
    def check_ffmpeg(self):
        """检查远程主机是否安装了ffmpeg"""
        try:
            result = self.session.run_ps('ffmpeg -version')
            if result.status_code == 0:
                print("✅ FFmpeg 已安装")
                return True
            else:
                print("❌ FFmpeg 未安装或不在PATH中")
                return False
        except Exception as e:
            print(f"❌ 检查FFmpeg时发生异常: {e}")
            return False
    
        
    def ClipLocal(self):
        

        """运行远端python脚本进行剪辑"""
        try:
            clip_cmd = f'python {self.current_dir}\\Clipper.py'
            print(f"🔄 开始运行远程剪辑脚本: Clipper.py")
            result = self.session.run_ps(clip_cmd)
            
            if result.status_code == 0:
                print("✅ 远程剪辑脚本运行完成")
                return True
            else:
                error_msg = result.std_err.decode('gbk') if result.std_err else "未知错误"
                print(f"❌ 远程剪辑脚本运行失败: {error_msg}")
                return False
                
        except Exception as e:
            print(f"❌ 运行远程剪辑脚本时发生异常: {e}")
            return False
    def finalClip(self,persent = 0.75,relative_path = "",input_name = "0-0.mkv",output_name = "output.mp4"):
        # ffmpeg -i input.mp4 -vf "crop=iw*0.75:ih*0.75:0:0,scale=1920:1080" output.mp4
        try:
            clip_cmd = f"ffmpeg -i {self.current_dir}/{relative_path}/{input_name} -vf \"crop=iw*{persent}:ih*{persent}:0:0,scale=1920:1080\" {self.current_dir}/{relative_path}/{output_name}"
            print(f"🔄 开始运行远程剪辑命令: {clip_cmd}")
            result = self.session.run_ps(clip_cmd)
            if result.status_code == 0:
                print("✅ 远程剪辑脚本运行完成")
                return True
            else:
                error_msg = result.std_err.decode('gbk') if result.std_err else "未知错误"
                print(f"❌ 远程剪辑脚本运行失败: {error_msg}")
                return False
                
        except Exception as e:
            print(f"❌ 运行远程剪辑脚本时发生异常: {e}")

    def RemoteClip(self,input_name1 = "input1.mkv",input_name2 = "input2.mkv",input_name3 = "input3.mkv",input_name4 = "input4.mkv",relative_path = "",output_name = "output.mkv"):
        try:
            clip_cmp = f"python {self.current_dir}\\video_grid.py "
            clip_cmp += "-i "
            if(input_name1!= ""):
                clip_cmp += f"{self.current_dir}/{relative_path}/{input_name1} "
            else:
                clip_cmp += f"empty "
            
            if(input_name2!= ""):
                clip_cmp += f"{self.current_dir}/{relative_path}/{input_name2} "
            else:
                clip_cmp += f"empty "
            
            if(input_name3!= ""):
                clip_cmp += f"{self.current_dir}/{relative_path}/{input_name3} "
            else:
                clip_cmp += f"empty "

            if(input_name4!= ""):
                clip_cmp += f"{self.current_dir}/{relative_path}/{input_name4} "
            else:
                clip_cmp += f"empty "
            
            clip_cmp += f"-o {self.current_dir}/{relative_path}/{output_name}"

            print("合成视频命令",clip_cmp)

            print(f"🔄 开始运行远程剪辑命令: 合成{relative_path}目录下的{input_name1}、{input_name2}、{input_name3}、{input_name4}为{output_name}")
            result = self.session.run_ps(clip_cmp)

            if result.status_code == 0:
                print("✅ 远程视频剪辑完成")
                return True
            else:
                error_msg = result.std_err.decode('gbk') if result.std_err else "未知错误"
                print(f"❌ 远程视频剪辑失败: {error_msg}")
                return False
        except Exception as e:
            print(f"❌ 运行远程视频剪辑时发生异常: {e}")
            return False
    
    def remote_pwd(self):
        """
        获取远程主机当前目录路径
        """
        try:
            pwd_cmd = 'Get-Location'
            result = self.session.run_ps(pwd_cmd)
            
            if result.status_code == 0 and result.std_out:
                current_path = result.std_out.decode('gbk').strip()
                print(f"📂 远程主机当前目录: {current_path}")
                return current_path
            else:
                print("❌ 无法获取远程主机当前目录")
                return None
                
        except Exception as e:
            print(f"❌ 获取远程主机当前目录时发生异常: {e}")
            return None


# 使用示例
if __name__ == "__main__":
    # 初始化连接
    remote = RemoteWindowsController(
        ip='192.168.137.1',
        username='akil6', 
        password='a987654321444'
    )
    
    # 检查ffmpeg
    remote.check_ffmpeg()
    
    # 切换到目标目录
    remote.change_directory("D:\\records")
    # remote.ClipLocal()
    remote.remote_pwd()
    remote.ClipLocal()
    # remote.RemoteClip(input_name1 = "1.mkv",input_name2 = "2.mkv",input_name3 = "3.mkv",input_name4 = "4.mkv",relative_path = "output\\枫_最对味",output_name = "output.mkv")

    
    # 列出文件
    # remote.list_files()
    # remote.copy_file("tmp.txt","output/haha.txt")
    # 缩放视频示例
    # remote.resize_video("sky.mp4", "sky_48x27.mp4", "48x27")
    
    # 使用后台方式缩放视频（推荐用于大文件）
    # remote.resize_video_with_progress("input.mp4", "output_48x27.mp4", "48x27")
    
    # 删除文件示例
    # remote.delete_file("output_48x27.mp4")