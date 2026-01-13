import mido
import pretty_midi
import os

class MidiMusicPlayer:
    def __init__(self, arr=None):
        # 音符映射定义（钢琴键盘映射）
        self.note_to_index = {
            # C0-B0
            21: 0,   
                22: 52,  
            23: 1,
            # C1-B1
            24: 2,   
                25: 53,  
            26: 3,   
                27: 54,  
            28: 4,   
            29: 5,   
                30: 55,  
            31: 6,  
                32: 56,  
            33: 7,  
                34: 57,  
            35: 8,
            # C2-B2
            36: 9,  
                37: 58, 
            38: 10, 
                39: 59, 
            40: 11, 
            41: 12, 
                42: 60, 
            43: 13, 
                44: 61, 
            45: 14, 
                46: 62, 
            47: 15,
            # C3-B3
            48: 16, 
                49: 63, 
            50: 17, 
                51: 64, 
            #===========================================
            52: 18, 
            53: 19, 
                54: 65, 
            55: 20, 
                56: 66, 
            57: 21, 
                58: 67, 
            59: 22,
            # C4-B4 (中央C在C4)
            60: 23, 
                61: 68, 
            62: 24, 
                63: 69, 
            64: 25, 
            65: 26, 
                66: 70, 
            67: 27, 
                68: 71, 
            69: 28, 
                70: 72, 
            71: 29,
            # C5-B5
            72: 30, 
                73: 73, 
            74: 31, 
                75: 74, 
            76: 32, 
            77: 33, 
                78: 75, 
            79: 34, 
                80: 76, 
            #===========================================
            81: 35, 
                82: 77, 
            83: 36,
            # C6-B6
            84: 37, 
                85: 78, 
            86: 38, 
                87: 79, 
            88: 39, 
            89: 40, 
                90: 80, 
            91: 41, 
                92: 81, 
            93: 42, 
                94: 82, 
            95: 43,
            # C7-B7
            96: 44, 
                97: 83, 
            98: 45, 
                99: 84, 
            100: 46, 
            101: 47, 
                102: 85, 
            103: 48, 
                104: 86, 
            105: 49, 
                106: 87, 
            107: 50,
            # C8
            108: 51
        }
        # Lua脚本
        self.lua_script = self._init_lua_scripts()
        
    def _init_lua_scripts(self):
        """初始化Lua脚本"""
        return []
    def ticks_to_seconds(self,current_ticks, tempo_changes, ticks_per_beat):
        """
        将ticks转换为秒，考虑tempo变化
        
        参数:
            current_ticks: 要转换的tick数
            tempo_changes: list of (tempo, tick) 按tick排序
            ticks_per_beat: MIDI文件的PPQN
        返回:
            对应的秒数
        """
        
        default_tempo = 500000  # 120 BPM
        # 如果没有tempo变化，使用默认tempo
        if not tempo_changes:
            return mido.tick2second(current_ticks, ticks_per_beat, default_tempo)
        
        # 找到current_ticks所在的tempo段
        segment_start_tick = 0
        segment_start_tempo = tempo_changes[0]['tempo']
        total_seconds = 0.0
        
        # 处理第一个tempo段（0到第一个tempo事件）
        if current_ticks <= tempo_changes[0]['tick']:
            # 在当前tempo段内
            ticks_in_segment = current_ticks - segment_start_tick
            
            segment_seconds = mido.tick2second(ticks_in_segment, ticks_per_beat, default_tempo)
            return segment_seconds
        
        # 加上第一个tempo段的时间
        first_segment_ticks = tempo_changes[0]['tick'] - segment_start_tick
        
        total_seconds += mido.tick2second(first_segment_ticks, ticks_per_beat, default_tempo)
        
        # 处理中间的tempo段
        for i in range(len(tempo_changes) - 1):
            segment_start_tick = tempo_changes[i]['tick']
            segment_start_tempo = tempo_changes[i]['tempo']
            segment_end_tick = tempo_changes[i + 1]['tick']
            
            if current_ticks <= segment_end_tick:
                # 在当前tempo段内
                ticks_in_segment = current_ticks - segment_start_tick
                segment_seconds = mido.tick2second(ticks_in_segment, ticks_per_beat, segment_start_tempo)
                return total_seconds + segment_seconds
            else:
                # 加上整个tempo段的时间
                segment_ticks = segment_end_tick - segment_start_tick
                segment_seconds = mido.tick2second(segment_ticks, ticks_per_beat, segment_start_tempo)
                total_seconds += segment_seconds
        
        # 处理最后一个tempo段（最后一个tempo事件之后）
        last_tempo_change = tempo_changes[-1]
        segment_start_tick = last_tempo_change['tick']
        segment_start_tempo = last_tempo_change['tempo']
        
        ticks_in_segment = current_ticks - segment_start_tick
        segment_seconds = mido.tick2second(ticks_in_segment, ticks_per_beat, segment_start_tempo)
        
        return total_seconds + segment_seconds
    
    def parse_midi_file(self,midi_path):
        if not os.path.exists(midi_path):
            raise FileNotFoundError(f"MIDI文件不存在: {midi_path}")
        
        midi = pretty_midi.PrettyMIDI(midi_path)
        my_track = []
        for inst in midi.instruments:
            for note in inst.notes:
                my_track.append({'note':note.pitch,'time':int(round(note.start*1000.0))})
        my_track.sort(key=lambda x: x['time'])
        return my_track

        
        return my_tracks
    def split_tracks_to_disjoint(self,original_track, threshold=200):
        """
        将原始音轨拆分成多个不相交的音轨
        
        Args:
            original_track: 原始音轨, events数组
            threshold: 相交判断阈值（毫秒）
        
        Returns:
            list: 不相交的音轨列表
        """
        new_notes_all = original_track

        new_notes_all.sort(key=lambda x: x['time'])

        new_notes_three = [[],[],[]]
        for note in new_notes_all:
            index = note['note']
            if index <= 51:
                new_notes_three[0].append(note)
            elif index <= 80:
                new_notes_three[1].append(note)
            else:
                new_notes_three[2].append(note)


        new_track_all = []
        for new_notes in new_notes_three:
            new_track = [] 
            flag_put = False
            for note in new_notes: # note 是将要放入的音符，tmp_notes是已有轨道
                flag_put = False
                # 遍历new_tracks,查看是否由机会放入轨道且正交
                for tmp_notes in new_track:
                    if note['time'] - tmp_notes[-1]['time'] >= threshold:
                        tmp_notes.append(note)
                        flag_put = True
                        break
                if flag_put == False: # 若没有机会放入任何轨道，则新建轨道
                    new_track.append([note])
            new_track_all.extend(new_track)

        return new_track_all


    
    def play_midi(self, midi_path,threshold=400):
        """
        播放MIDI文件
        
        Args:
            midi_path: MIDI文件路径
            track_index: 轨道索引
            max_notes: 最大音符数量（用于测试）
            debug: 是否输出调试信息
        """
        try:
            tracks = self.split_tracks_to_disjoint(self.parse_midi_file(midi_path),threshold)
            print(f"解析到 {len(tracks)} 条轨道")
            # for events in tracks:
            #     print(f"轨道包含 {len(events)} 个事件")
            minval = 88
            maxval = 0
            for events in tracks:  # 仅播放第一个轨道
                category = 0
                if events[0]['note'] <=51:
                    category = 0
                elif events[0]['note'] <=80:
                    category = 1
                else:
                    category = 2
                lua_script = f"resetPianoPos({category})\nplaySequence("+"{"
                for event in events:
                    index = event['note']
                    if(minval>index):
                        minval = index
                    if(maxval<index):
                        maxval = index
                    if(index>108 or index<21):
                        continue
                    lua_script+="{"+f"{self.note_to_index[index]},{event['time']}"+"},\n"
                lua_script=lua_script[:-2] + "})\n"
                self.lua_script.append(lua_script)
            print("minval:",minval)
            print("maxval:",maxval)
        except Exception as e:
            print(f"播放MIDI文件时出错: {e}")
            
        
    
    def get_script(self):
        """获取生成的Lua脚本"""
        return self.lua_script
    
    def save_script(self, file_path):
        """保存Lua脚本到文件"""
        with open(file_path, 'w', encoding='utf-8') as f:
            for script in self.lua_script:
                f.write(script)
                f.write("\t\n")
        print(f"Lua脚本已保存到: {file_path}")
    def read_script(self, file_path):
        """保存Lua脚本到文件"""
        content = ""
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        content_list = content.split("\t\n")
        self.lua_script = content_list
        



    def reset(self):
        """重置播放器状态"""
        self.nowPos = 25
        self.current_time = 0
        self.lua_script = self._init_lua_scripts()








# 使用示例
if __name__ == "__main__":
    import requests
    from time import sleep
    
    print("Sending Lua script to ESP32...")
    # 等待 10 秒以确保 ESP32 已准备好接收请求
    
    # ESP32 的 IP 地址和接口路径
    url = "http://192.168.137.4/run"
    # 创建播放器实例
    player = MidiMusicPlayer()
    
    # 方法1: 播放简单的音符序列
    #sequence = [0, 51, 54, 55, 56, 57]
    #player.play_sequence(sequence, debug=True)
    
    # 方法2: 播放MIDI文件
    player.play_midi("风居住过的街道.mid",450)
    
    # 获取生成的Lua脚本
    # player.read_script("rushe.music")
    # lua_scripts = player.get_script()

    # for script in lua_scripts:
    #         print(script)
    #player.save_script("rushe.music")

    # for lua_script in lua_scripts:
    #         print(lua_script,"\n -------------------\n")

    # print(len(lua_scripts))
    
    if False:
        sleep(10)
        for lua_script in lua_scripts:
            # 发送 POST 请求
            start = """
delay(50)
keyPressed({HID_KEY_GRAVE})
delay(50)
keyReleased()
delay(50)
keyInput("kill")
delay(50)
keyPressed({HID_KEY_ENTER})
delay(50)
keyReleased()
delay(50)
keyPressed({HID_KEY_GRAVE})
delay(50)
keyReleased()
"""
            response = requests.post(url, data=start)
            sleep(15)
            
            response = requests.post(url, data=lua_script)
        
        
            # 打印响应结果
            # print("Status Code:", response.status_code)
            # print("Response Text:", response.text)
        end = """
delay(50)
keyPressed({HID_KEY_GRAVE})
delay(50)
keyReleased()
delay(50)
        """
        response = requests.post(url, data=end)
    
    # 保存到文件
    # player.save_script("output.lua")