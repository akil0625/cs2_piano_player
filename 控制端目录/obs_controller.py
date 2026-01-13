from obswebsocket import obsws
from obswebsocket import requests as obrequests

class OBSRecorder:
    def __init__(self, ip="192.168.137.1", port=4455, password=""):
        """
        初始化 OBS 录制控制器
        
        Args:
            ip: OBS WebSocket IP地址，默认 192.168.137.1
            port: OBS WebSocket 端口，默认 4455
            password: 连接密码，默认空密码
        """
        self.ip = ip
        self.port = port
        self.password = password
        self.ws = None
        self.is_connected = False
        
    def connect(self):
        """连接到 OBS WebSocket"""
        try:
            self.ws = obsws(self.ip, self.port, self.password)
            self.ws.connect()
            self.is_connected = True
            print(f"✅ 已连接到 OBS: {self.ip}:{self.port}")
            return True
        except Exception as e:
            print(f"❌ 连接失败: {e}")
            return False
    
    def disconnect(self):
        """断开 OBS 连接"""
        if self.ws and self.is_connected:
            self.ws.disconnect()
            self.is_connected = False
            print("🔌 已断开 OBS 连接")
    
    def set_filename(self, filename):
        pass

    
    def start_recording(self):
        """开始录制"""
        if not self.is_connected:
            print("❌ 未连接到 OBS，请先调用 connect()")
            return False
        
        try:
            result = self.ws.call(obrequests.StartRecord())
            if result.status:
                print("🔴 开始录制")
                return True
            else:
                print("❌ 开始录制失败")
                return False
        except Exception as e:
            print(f"❌ 开始录制失败: {e}")
            return False
    
    def stop_recording(self):
        """停止录制"""
        if not self.is_connected:
            print("❌ 未连接到 OBS，请先调用 connect()")
            return False
        
        try:
            result = self.ws.call(obrequests.StopRecord())
            if result.status:
                print("⏹️ 停止录制")
                return True
            else:
                print("❌ 停止录制失败")
                return False
        except Exception as e:
            print(f"❌ 停止录制失败: {e}")
            return False
    
    def get_recording_status(self):
        """获取录制状态"""
        if not self.is_connected:
            print("❌ 未连接到 OBS，请先调用 connect()")
            return None
        
        try:
            status = self.ws.call(obrequests.GetRecordStatus())
            return status.datain
        except Exception as e:
            print(f"❌ 获取录制状态失败: {e}")
            return None
    
    def __enter__(self):
        """支持 with 语句"""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """退出 with 语句时自动断开连接"""
        self.disconnect()

# 使用示例
if __name__ == "__main__":
    # 传统方式
    obs = OBSRecorder()  # 使用默认参数
    
    if obs.connect():
        
        # 开始录制
        if obs.start_recording():
            input("录制中...按回车停止录制")
            obs.stop_recording()
        
        # 断开连接
        obs.disconnect()
#filenme = "%CCYY-%MM-%DD %hh-%mm-%ss"