#ifndef PIANO_H
#define PIANO_H

void resetPianoPos(int pos_num);
void gotoC(int newPos,int delayMs);

struct NoteEvent {
    int8_t note;        // 音符位置（0-87），int8_t足够
    int32_t time_point;  // 从序列开始的绝对时间点（毫秒），int32_t可表示约24天
};

typedef struct NoteEvent NoteEvent;
void playSequence(NoteEvent events[], int event_count);

#define A0   0
#define Bb0  52
#define B0   1

#define C1   2
#define Db1  53
#define D1   3
#define Eb1  54
#define E1   4
#define F1   5
#define Gb1  55
#define G1   6
#define Ab1  56
#define A1   7
#define Bb1  57
#define B1   8

#define C2   9
#define Db2  58
#define D2   10
#define Eb2  59
#define E2   11
#define F2   12
#define Gb2  60
#define G2   13
#define Ab2  61
#define A2   14
#define Bb2  62
#define B2   15

#define C3   16
#define Db3  63
#define D3   17
#define Eb3  64  // 修正：原为Eb2
#define E3   18
#define F3   19
#define Gb3  65
#define G3   20
#define Ab3  66
#define A3   21
#define Bb3  67
#define B3   22

#define C4   23
#define Db4  68
#define D4   24
#define Eb4  69  // 修正：原为Eb5
#define E4   25
#define F4   26
#define Gb4  70
#define G4   27
#define Ab4  71
#define A4   28
#define Bb4  72
#define B4   29

#define C5   30
#define Db5  73
#define D5   31
#define Eb5  74
#define E5   32
#define F5   33
#define Gb5  75
#define G5   34
#define Ab5  76
#define A5   35
#define Bb5  77
#define B5   36

#define C6   37
#define Db6  78
#define D6   38
#define Eb6  79
#define E6   39
#define F6   40
#define Gb6  80
#define G6   41
#define Ab6  81
#define A6   42
#define Bb6  82
#define B6   43

#define C7   44
#define Db7  83
#define D7   45
#define Eb7  84
#define E7   46
#define F7   47
#define Gb7  85
#define G7   48
#define Ab7  86
#define A7   49
#define Bb7  87
#define B7   50

#define C8   51


#endif