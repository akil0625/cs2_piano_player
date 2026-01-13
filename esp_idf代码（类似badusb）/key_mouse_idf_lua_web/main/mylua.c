#include <stdlib.h>
#include "mylua.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "class/hid/hid_device.h"
#include "mouse_and_keyboard.h"
#include "piano.h"

#define PUSH_KEY(key) do { \
    lua_pushinteger(L, HID_KEY_##key); \
    lua_setglobal(L, "HID_KEY_" #key); \
} while(0)

// keyPressed({HID_KEY_A, HID_KEY_B})
int lua_keyPressed(lua_State *L) {
    luaL_checktype(L, 1, LUA_TTABLE);
    uint8_t keycode[6] = {0};
    int len = lua_rawlen(L, 1);
    for (int i = 0; i < len && i < 6; i++) {
        lua_rawgeti(L, 1, i + 1);
        keycode[i] = lua_tointeger(L, -1);
        lua_pop(L, 1);
    }
    keyPressed(keycode);
    return 0;
}

int lua_keyReleased(lua_State *L) {
    keyReleased();
    return 0;
}

int lua_mouseMove(lua_State *L) {
    int dx = luaL_checkinteger(L, 1);
    int dy = luaL_checkinteger(L, 2);
    mouseMove((int8_t)dx, (int8_t)dy);
    return 0;
}

int lua_mouseClick(lua_State *L) {
    int mask = luaL_checkinteger(L, 1);
    mouseClick((uint8_t)mask);
    return 0;
}

int lua_delay(lua_State *L) {
    int ms = luaL_checkinteger(L, 1);
    vTaskDelay(pdMS_TO_TICKS(ms));
    return 0;
}

    // Lua绑定函数
int lua_keyInput(lua_State *L) {
    const char* str = luaL_checkstring(L, 1);
    keyInput(str);
    return 0;
}

void gotoC(int newPos,int delayMs);

int lua_gotoC(lua_State *L){
    int newPos = luaL_checkinteger(L, 1);
    int delayMs = luaL_checkinteger(L, 2);
    gotoC(newPos, delayMs);
    return 0;
}


int lua_resetPianoPos(lua_State *L) {
    int pos_num = luaL_checkinteger(L, 1);
    resetPianoPos(pos_num);
    return 0;
}

static int lua_playSequence(lua_State* L) {
    if (!lua_istable(L, 1)) {
        return luaL_error(L, "参数必须是一个表");
    }

    // 获取事件数量
    int event_count = luaL_len(L, 1);
    if (event_count == 0) {
        return 0;
    }

    // 分配临时数组存储事件
    NoteEvent* events = malloc(sizeof(NoteEvent) * event_count);
    if (!events) {
        return luaL_error(L, "内存分配失败");
    }

    // 解析Lua表
    for (int i = 1; i <= event_count; i++) {
        lua_rawgeti(L, 1, i);  // 获取 events[i]
        
        if (!lua_istable(L, -1)) {
            free(events);
            return luaL_error(L, "事件 %d 必须是一个表", i);
        }

        // 获取 note
        lua_rawgeti(L, -1, 1);
        if (!lua_isnumber(L, -1)) {
            free(events);
            return luaL_error(L, "事件 %d 的第一个元素必须是音符数字", i);
        }
        events[i-1].note = lua_tointeger(L, -1);
        lua_pop(L, 1);

        // 获取 time_point
        lua_rawgeti(L, -1, 2);
        if (!lua_isnumber(L, -1)) {
            free(events);
            return luaL_error(L, "事件 %d 的第二个元素必须是时间数字", i);
        }
        events[i-1].time_point = lua_tointeger(L, -1);
        lua_pop(L, 1);

        lua_pop(L, 1);  // 弹出当前事件表
    }

    // 调用播放函数
    playSequence(events, event_count);

    free(events);
    
    return 0;
}

void register_hid_to_lua(lua_State *L) {
    lua_register(L, "keyPressed", lua_keyPressed);
    lua_register(L, "keyReleased", lua_keyReleased);
    lua_register(L, "mouseMove", lua_mouseMove);
    lua_register(L, "mouseClick", lua_mouseClick);
    lua_register(L, "delay", lua_delay);
    lua_register(L, "keyInput", lua_keyInput);
    lua_register(L, "gotoC", lua_gotoC);
    lua_register(L, "resetPianoPos", lua_resetPianoPos);
    lua_register(L, "playSequence", lua_playSequence);

    // 注册宏值
    lua_pushinteger(L, TU_BIT(0)); lua_setglobal(L, "MOUSE_BUTTON_LEFT");
    lua_pushinteger(L, TU_BIT(1)); lua_setglobal(L, "MOUSE_BUTTON_RIGHT");
    lua_pushinteger(L, TU_BIT(2)); lua_setglobal(L, "MOUSE_BUTTON_MIDDLE");
    lua_pushinteger(L, TU_BIT(3)); lua_setglobal(L, "MOUSE_BUTTON_BACKWARD");
    lua_pushinteger(L, TU_BIT(4)); lua_setglobal(L, "MOUSE_BUTTON_FORWARD");

    // 示例键码
    PUSH_KEY(A);
    PUSH_KEY(B);
    PUSH_KEY(C);
    PUSH_KEY(C);
    PUSH_KEY(D);
    PUSH_KEY(E);
    PUSH_KEY(F);
    PUSH_KEY(G);
    PUSH_KEY(H);
    PUSH_KEY(I);
    PUSH_KEY(J);
    PUSH_KEY(K);
    PUSH_KEY(L);
    PUSH_KEY(M);
    PUSH_KEY(N);
    PUSH_KEY(O);
    PUSH_KEY(P);
    PUSH_KEY(Q);
    PUSH_KEY(R);
    PUSH_KEY(S);
    PUSH_KEY(T);
    PUSH_KEY(U);
    PUSH_KEY(V);
    PUSH_KEY(W);
    PUSH_KEY(X);
    PUSH_KEY(Y);
    PUSH_KEY(Z);
    PUSH_KEY(ENTER);
    PUSH_KEY(ESCAPE);
    PUSH_KEY(SHIFT_LEFT);
    PUSH_KEY(CONTROL_LEFT);
    PUSH_KEY(GRAVE);
    PUSH_KEY(SPACE);

}

void init_lua(lua_State **L) {
    *L = luaL_newstate();
    luaL_openlibs(*L);
    register_hid_to_lua(*L);  // 注册 keyPressed、keyReleased、delay 等
}