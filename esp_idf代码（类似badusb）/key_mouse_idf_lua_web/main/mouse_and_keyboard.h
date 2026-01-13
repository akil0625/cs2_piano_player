#ifndef __MOUSE_AND_KEYBOARDD__
#define __MOUSE_AND_KEYBOARDD__
#include <stdlib.h>

void init_USB();

//示例:数组中的是可以为：HID_KEY_W
//keycode长度为6字节
void keyPressed(uint8_t * keycode);

void keyReleased();

void mouseMove(int8_t delta_x, int8_t delta_y);

/*
MOUSE_BUTTON_LEFT     = TU_BIT(0), ///< Left button
MOUSE_BUTTON_RIGHT    = TU_BIT(1), ///< Right button
MOUSE_BUTTON_MIDDLE   = TU_BIT(2), ///< Middle button
MOUSE_BUTTON_BACKWARD = TU_BIT(3), ///< Backward button,
MOUSE_BUTTON_FORWARD  = TU_BIT(4), ///< Forward button,
*/
void mouseClick(uint8_t button_mask);

void keyInput(const char* str);



#endif