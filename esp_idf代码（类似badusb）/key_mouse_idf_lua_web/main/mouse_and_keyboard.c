#include "mouse_and_keyboard.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "tinyusb.h"
#include "class/hid/hid_device.h"


// Mouse Report Descriptor Template
#define MY_OWN_TUD_HID_REPORT_DESC_MOUSE(...) \
  HID_USAGE_PAGE ( HID_USAGE_PAGE_DESKTOP      )                   ,\
  HID_USAGE      ( HID_USAGE_DESKTOP_MOUSE     )                   ,\
  HID_COLLECTION ( HID_COLLECTION_APPLICATION  )                   ,\
    /* Report ID if any */\
    __VA_ARGS__ \
    HID_USAGE      ( HID_USAGE_DESKTOP_POINTER )                   ,\
    HID_COLLECTION ( HID_COLLECTION_PHYSICAL   )                   ,\
      HID_USAGE_PAGE  ( HID_USAGE_PAGE_BUTTON  )                   ,\
        HID_USAGE_MIN   ( 1                                      ) ,\
        HID_USAGE_MAX   ( 5                                      ) ,\
        HID_LOGICAL_MIN ( 0                                      ) ,\
        HID_LOGICAL_MAX ( 1                                      ) ,\
        /* Left, Right, Middle, Backward, Forward buttons */ \
        HID_REPORT_COUNT( 5                                      ) ,\
        HID_REPORT_SIZE ( 1                                      ) ,\
        HID_INPUT       ( HID_DATA | HID_VARIABLE | HID_ABSOLUTE ) ,\
        /* 3 bit padding */ \
        HID_REPORT_COUNT( 1                                      ) ,\
        HID_REPORT_SIZE ( 3                                      ) ,\
        HID_INPUT       ( HID_CONSTANT                           ) ,\
      HID_USAGE_PAGE  ( HID_USAGE_PAGE_DESKTOP )                   ,\
        /* X, Y position [-127, 127] */ \
        HID_USAGE       ( HID_USAGE_DESKTOP_X                    ) ,\
        HID_USAGE       ( HID_USAGE_DESKTOP_Y                    ) ,\
        HID_LOGICAL_MIN ( 0x81                                 ) ,\
        HID_LOGICAL_MAX ( 0x7f                                 ) ,\
        HID_REPORT_COUNT( 2                                      ) ,\
        HID_REPORT_SIZE ( 8                                      ) ,\
        HID_INPUT       ( HID_DATA | HID_VARIABLE | HID_RELATIVE ) ,\
        /* Verital wheel scroll [-127, 127] */ \
        HID_USAGE       ( HID_USAGE_DESKTOP_WHEEL                )  ,\
        HID_LOGICAL_MIN ( 0x81                                   )  ,\
        HID_LOGICAL_MAX ( 0x7f                                   )  ,\
        HID_REPORT_COUNT( 1                                      )  ,\
        HID_REPORT_SIZE ( 8                                      )  ,\
        HID_INPUT       ( HID_DATA | HID_VARIABLE | HID_RELATIVE )  ,\
      HID_USAGE_PAGE  ( HID_USAGE_PAGE_CONSUMER ), \
       /* Horizontal wheel scroll [-127, 127] */ \
        HID_USAGE_N     ( HID_USAGE_CONSUMER_AC_PAN, 2           ), \
        HID_LOGICAL_MIN ( 0x81                                   ), \
        HID_LOGICAL_MAX ( 0x7f                                   ), \
        HID_REPORT_COUNT( 1                                      ), \
        HID_REPORT_SIZE ( 8                                      ), \
        HID_INPUT       ( HID_DATA | HID_VARIABLE | HID_RELATIVE ), \
    HID_COLLECTION_END                                            , \
  HID_COLLECTION_END \


/************* TinyUSB descriptors ****************/

#define TUSB_DESC_TOTAL_LEN      (TUD_CONFIG_DESC_LEN + CFG_TUD_HID * TUD_HID_DESC_LEN)

/**
 * @brief HID report descriptor
 *
 * In this example we implement Keyboard + Mouse HID device,
 * so we must define both report descriptors
 */
const uint8_t hid_report_descriptor[] = {
    TUD_HID_REPORT_DESC_KEYBOARD(HID_REPORT_ID(HID_ITF_PROTOCOL_KEYBOARD)),
    TUD_HID_REPORT_DESC_MOUSE(HID_REPORT_ID(HID_ITF_PROTOCOL_MOUSE))
};

/**
 * @brief String descriptor
 */
const char* hid_string_descriptor[5] = {
    // array of pointer to string descriptors
    (char[]){0x09, 0x04},  // 0: is supported language is English (0x0409)
    "TinyUSB",             // 1: Manufacturer
    "TinyUSB Device",      // 2: Product
    "123456",              // 3: Serials, should use chip ID
    "Example HID interface",  // 4: HID
};

/**
 * @brief Configuration descriptor
 *
 * This is a simple configuration descriptor that defines 1 configuration and 1 HID interface
 */
static const uint8_t hid_configuration_descriptor[] = {
    // Configuration number, interface count, string index, total length, attribute, power in mA
    TUD_CONFIG_DESCRIPTOR(1, 1, 0, TUSB_DESC_TOTAL_LEN, TUSB_DESC_CONFIG_ATT_REMOTE_WAKEUP, 100),

    // Interface number, string index, boot protocol, report descriptor len, EP In address, size & polling interval
    TUD_HID_DESCRIPTOR(0, 4, false, sizeof(hid_report_descriptor), 0x81, 16, 10),
};

/********* TinyUSB HID callbacks ***************/

// Invoked when received GET HID REPORT DESCRIPTOR request
// Application return pointer to descriptor, whose contents must exist long enough for transfer to complete
uint8_t const *tud_hid_descriptor_report_cb(uint8_t instance)
{
    // We use only one interface and one HID report descriptor, so we can ignore parameter 'instance'
    return hid_report_descriptor;
}

// Invoked when received GET_REPORT control request
// Application must fill buffer report's content and return its length.
// Return zero will cause the stack to STALL request
uint16_t tud_hid_get_report_cb(uint8_t instance, uint8_t report_id, hid_report_type_t report_type, uint8_t* buffer, uint16_t reqlen)
{
    (void) instance;
    (void) report_id;
    (void) report_type;
    (void) buffer;
    (void) reqlen;

    return 0;
}

// Invoked when received SET_REPORT control request or
// received data on OUT endpoint ( Report ID = 0, Type = 0 )
void tud_hid_set_report_cb(uint8_t instance, uint8_t report_id, hid_report_type_t report_type, uint8_t const* buffer, uint16_t bufsize)
{
}

/********* Application ***************/


void keyPressed(uint8_t * keycode)
{
    tud_hid_keyboard_report(HID_ITF_PROTOCOL_KEYBOARD, 0, keycode);
}

void keyReleased()
{
    tud_hid_keyboard_report(HID_ITF_PROTOCOL_KEYBOARD, 0, NULL);
}


typedef struct TU_ATTR_PACKED
{
  uint8_t buttons; /**< buttons mask for currently pressed buttons in the mouse. */
  int16_t  x;       /**< Current delta x movement of the mouse. */
  int16_t  y;       /**< Current delta y movement on the mouse. */
  int8_t  wheel;   /**< Current delta wheel movement on the mouse. */
  int8_t  pan;     // using AC Pan
} hid_mouse_report_16bit_t;


// void mouseMove(int16_t delta_x, int16_t delta_y) {

//     hid_mouse_report_16bit_t report = {
//         .buttons = 0,
//         .x = __builtin_bswap16(delta_x),
//         .y = __builtin_bswap16(delta_y),
//         .wheel = 0,
//         .pan = 0
//     };
    
//     tud_hid_n_report(0, HID_ITF_PROTOCOL_MOUSE, &report, sizeof(report));
//     printf("Report sent: x=%d, y=%d\n", report.x, report.y);
// }

// /*
// MOUSE_BUTTON_LEFT     = TU_BIT(0), ///< Left button
// MOUSE_BUTTON_RIGHT    = TU_BIT(1), ///< Right button
// MOUSE_BUTTON_MIDDLE   = TU_BIT(2), ///< Middle button
// MOUSE_BUTTON_BACKWARD = TU_BIT(3), ///< Backward button,
// MOUSE_BUTTON_FORWARD  = TU_BIT(4), ///< Forward button,
// */
// void mouseClick(uint8_t button_mask)
// {
//     hid_mouse_report_16bit_t report = {
//         .buttons = button_mask,
//         .x = 0,
//         .y = 0,
//         .wheel = 0,
//         .pan = 0
//     };
    
//     tud_hid_n_report(0, HID_ITF_PROTOCOL_MOUSE, &report, sizeof(report));
// }

void mouseMove(int8_t delta_x, int8_t delta_y)
{
    tud_hid_mouse_report(HID_ITF_PROTOCOL_MOUSE, 0x00, delta_x, delta_y, 0, 0);
}

/*
MOUSE_BUTTON_LEFT     = TU_BIT(0), ///< Left button
MOUSE_BUTTON_RIGHT    = TU_BIT(1), ///< Right button
MOUSE_BUTTON_MIDDLE   = TU_BIT(2), ///< Middle button
MOUSE_BUTTON_BACKWARD = TU_BIT(3), ///< Backward button,
MOUSE_BUTTON_FORWARD  = TU_BIT(4), ///< Forward button,
*/
void mouseClick(uint8_t button_mask)
{
    tud_hid_mouse_report(HID_ITF_PROTOCOL_MOUSE, button_mask, 0, 0, 0, 0);
}


// 字符到键码的映射函数
uint8_t charToKeycode(char c) {
    // 小写字母 (a-z)
    if (c >= 'a' && c <= 'z') {
        return HID_KEY_A + (c - 'a');
    }
    // 大写字母 (A-Z) - 需要shift修饰键
    else if (c >= 'A' && c <= 'Z') {
        return HID_KEY_A + (c - 'A');
    }
    // 数字 (0-9)
    else if (c >= '0' && c <= '9') {
        if (c == '0') return HID_KEY_0;
        return HID_KEY_1 + (c - '1');
    }
    // 空格
    else if (c == ' ') {
        return HID_KEY_SPACE;
    }
    // 其他字符可以继续扩展...
    else {
        switch (c) {
            case '!': return HID_KEY_1;
            case '@': return HID_KEY_2;
            case '#': return HID_KEY_3;
            case '$': return HID_KEY_4;
            case '%': return HID_KEY_5;
            case '^': return HID_KEY_6;
            case '&': return HID_KEY_7;
            case '*': return HID_KEY_8;
            case '(': return HID_KEY_9;
            case ')': return HID_KEY_0;
            case '-': return HID_KEY_MINUS;
            case '=': return HID_KEY_EQUAL;
            case '[': return HID_KEY_BRACKET_LEFT;
            case ']': return HID_KEY_BRACKET_RIGHT;
            case '\\': return HID_KEY_BACKSLASH;
            case ';': return HID_KEY_SEMICOLON;
            case '\'': return HID_KEY_APOSTROPHE;
            case ',': return HID_KEY_COMMA;
            case '.': return HID_KEY_PERIOD;
            case '/': return HID_KEY_SLASH;
            case '\n': return HID_KEY_ENTER;
            case '\t': return HID_KEY_TAB;
            // 更多字符...



            // 数字行符号（需要Shift）
            case '_': return HID_KEY_MINUS;
            case '+': return HID_KEY_EQUAL;

            // 括号和斜线
            case '{': return HID_KEY_BRACKET_LEFT;
            case '}': return HID_KEY_BRACKET_RIGHT;
            case '|': return HID_KEY_BACKSLASH;

            // 冒号和引号
            case ':': return HID_KEY_SEMICOLON;
            case '"': return HID_KEY_APOSTROPHE;

            // 尖括号和问号
            case '<': return HID_KEY_COMMA;
            case '>': return HID_KEY_PERIOD;
            case '?': return HID_KEY_SLASH;

            // 反引号和波浪号
            case '`': return HID_KEY_GRAVE;
            case '~': return HID_KEY_GRAVE;

            // 功能键 (F1-F12)
            case '\x01': return HID_KEY_F1;   // 可以用转义序列
            case '\x02': return HID_KEY_F2;
            // ... 直到 F12

            // 方向键 (可以用转义序列)
            case '\x11': return HID_KEY_ARROW_UP;
            case '\x12': return HID_KEY_ARROW_DOWN;
            case '\x13': return HID_KEY_ARROW_LEFT;
            case '\x14': return HID_KEY_ARROW_RIGHT;

            // 编辑键
            case '\x08': return HID_KEY_BACKSPACE;  // Backspace
            case '\x7F': return HID_KEY_DELETE;     // Delete
            case '\x1B': return HID_KEY_ESCAPE;     // Escape

            // 小键盘数字（如果需要区分）
            case '\xF0': return HID_KEY_KEYPAD_0;
            case '\xF1': return HID_KEY_KEYPAD_1;
            // ... 直到 KEYPAD_9

            // 小键盘符号
            case '\xFA': return HID_KEY_KEYPAD_ADD;          // 小键盘加号
            case '\xFB': return HID_KEY_KEYPAD_SUBTRACT;     // 小键盘减号  
            case '\xFC': return HID_KEY_KEYPAD_MULTIPLY;     // 小键盘乘号
            case '\xFD': return HID_KEY_KEYPAD_DIVIDE;       // 小键盘除号
            case '\xFE': return HID_KEY_KEYPAD_ENTER;        // 小键盘回车
            case '\xFF': return HID_KEY_KEYPAD_DECIMAL;       // 小键盘点号
            default: return 0; // 未知字符
        }
    }
}

// 字符到修饰键的映射
uint8_t charToModifier(char c) {
    // 大写字母需要Shift
    if (c >= 'A' && c <= 'Z') {
        return KEYBOARD_MODIFIER_LEFTSHIFT;
    }
    
    // 需要Shift的符号
    switch (c) {
        case '!': case '@': case '#': case '$': case '%':
        case '^': case '&': case '*': case '(': case ')':
        case '_': case '+': case '{': case '}': case '|':
        case ':': case '"': case '<': case '>': case '?':
        case '~':
            return KEYBOARD_MODIFIER_LEFTSHIFT;
        default:
            return 0;
    }
}


void keyInput(const char* str) {
    // 遍历字符串中的每个字符
    for (const char* p = str; *p != '\0'; p++) {
        uint8_t keycode = charToKeycode(*p);
        uint8_t modifier = charToModifier(*p);
        
        if (keycode != 0) {
            // 按下按键
            uint8_t keyreport[6] = {keycode, 0, 0, 0, 0, 0};
            tud_hid_keyboard_report(HID_ITF_PROTOCOL_KEYBOARD, modifier, keyreport);
            
            // 短暂延迟确保主机接收
            vTaskDelay(pdMS_TO_TICKS(10));
            
            // 释放按键
            tud_hid_keyboard_report(HID_ITF_PROTOCOL_KEYBOARD, 0, NULL);
            
            // 按键间延迟（可调整）
            vTaskDelay(pdMS_TO_TICKS(15));
        }
    }
}



void init_USB()
{
    const tinyusb_config_t tusb_cfg = {
        .device_descriptor = NULL,
        .string_descriptor = hid_string_descriptor,
        .string_descriptor_count = sizeof(hid_string_descriptor) / sizeof(hid_string_descriptor[0]),
        .external_phy = false,
        .configuration_descriptor = hid_configuration_descriptor,
    };

    ESP_ERROR_CHECK(tinyusb_driver_install(&tusb_cfg));
    
    while(!tud_mounted())
    {
        vTaskDelay(pdMS_TO_TICKS(100));
    }
}
