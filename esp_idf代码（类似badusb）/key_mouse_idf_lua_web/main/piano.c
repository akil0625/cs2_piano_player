#include <stdlib.h>
#include <math.h>
#include "piano.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "mouse_and_keyboard.h"
#include "class/hid/hid_device.h"
#include "esp_timer.h"
#include "esp_task_wdt.h"

// 中心点弹奏数组
//float arr[176]= {-817.464f, 255.576f,-809.129f, 264.798f,-799.684f, 274.353f,-789.460f, 285.019f,-779.793f, 294.575f,-769.014f, 305.574f,-756.458f, 317.463f,-743.458f, 328.463f,-729.345f, 341.018f,-712.679f, 356.240f,-694.679f, 369.573f,-675.012f, 385.461f,-655.012f, 400.683f,-631.013f, 417.016f,-605.013f, 436.126f,-574.125f, 454.458f,-538.347f, 473.902f,-496.904f, 493.235f,-452.792f, 514.346f,-402.348f, 533.678f,-350.126f, 552.678f,-293.126f, 567.344f,-225.015f, 580.677f,-152.905f, 593.232f,-75.571f, 599.565f,3.207f, 599.454f,84.762f, 598.232f,144.429f, 594.566f,221.317f, 583.566f,291.316f, 568.234f,356.649f, 552.235f,412.871f, 533.569f,462.870f, 512.570f,503.982f, 495.349f,537.759f, 479.128f,571.870f, 458.239f,601.426f, 438.239f,627.648f, 420.906f,651.758f, 404.018f,673.758f, 387.797f,693.314f, 371.241f,711.202f, 357.241f,727.202f, 343.131f,741.645f, 329.798f,756.537f, 318.354f,767.759f, 306.243f,779.316f, 295.910f,789.317f, 285.800f,798.650f, 276.133f,806.983f, 267.134f,814.651f, 258.801f,823.652f, 249.690f,-670.018f, 224.946f,-644.574f, 237.723f,-628.908f, 245.167f,-599.352f, 259.500f,-582.575f, 267.500f,-564.131f, 275.611f,-525.909f, 292.166f,-504.464f, 300.944f,-457.020f, 318.943f,-426.576f, 330.943f,-397.577f, 340.498f,-331.800f, 358.942f,-298.690f, 366.941f,-226.135f, 382.386f,-186.913f, 389.275f,-147.469f, 391.830f,-61.247f, 398.829f,-15.802f, 401.718f,65.309f, 399.385f,105.975f, 395.718f,148.308f, 393.719f,227.197f, 382.164f,265.307f, 375.498f,334.418f, 358.833f,366.084f, 351.389f,398.194f, 341.278f,451.526f, 323.278f,474.971f, 313.723f,520.860f, 296.057f,543.083f, 286.946f,560.082f, 279.280f,595.304f, 262.836f,611.748f, 255.503f,639.415f, 241.281f,652.304f, 233.948f,666.858f, 226.615f};

// 三点弹奏数组
float arr[176]= {-529.000f, 463.909f,-488.999f, 488.909f,-446.999f, 506.909f,-392.999f, 525.910f,-336.998f, 547.910f,-276.999f, 559.910f,-212.999f, 572.910f,-135.999f, 581.910f,-64.999f, 587.910f,9.001f, 590.910f,84.001f, 588.910f,144.001f, 582.910f,221.001f, 568.910f,288.001f, 557.910f,345.001f, 539.909f,401.001f, 522.909f,452.001f, 501.909f,498.002f, 480.909f,-523.000f, 468.909f,-486.000f, 487.909f,-441.999f, 506.909f,-389.999f, 524.909f,-331.999f, 544.910f,-277.999f, 554.910f,-209.999f, 569.910f,-137.999f, 577.910f,-64.999f, 585.910f,11.001f, 584.910f,82.001f, 587.910f,160.001f, 575.910f,230.001f, 565.910f,298.001f, 553.910f,355.000f, 536.910f,409.001f, 518.909f,456.002f, 499.909f,-531.000f, 459.909f,-491.999f, 478.910f,-451.999f, 495.910f,-405.999f, 516.910f,-338.999f, 533.910f,-287.999f, 545.911f,-222.999f, 561.911f,-154.999f, 572.911f,-78.999f, 578.911f,-3.999f, 582.911f,70.001f, 577.911f,149.001f, 571.911f,213.001f, 561.911f,278.001f, 549.910f,338.001f, 534.910f,396.001f, 517.910f,445.001f, 496.910f,-437.999f, 424.907f,-347.998f, 447.907f,-302.998f, 461.908f,-202.998f, 487.908f,-147.999f, 491.908f,-88.999f, 496.908f,28.001f, 498.908f,92.001f, 501.908f,210.001f, 481.908f,257.001f, 471.908f,306.001f, 461.908f,400.001f, 431.907f,439.002f, 420.907f,-393.998f, 441.910f,-347.997f, 453.910f,-302.998f, 463.910f,-196.998f, 482.910f,-140.998f, 492.910f,-24.998f, 497.910f,34.002f, 493.910f,95.002f, 491.910f,211.002f, 484.910f,265.002f, 474.910f,371.002f, 451.910f,405.002f, 433.909f,-437.998f, 418.910f,-355.998f, 447.910f,-309.998f, 456.910f,-203.998f, 477.911f,-154.998f, 483.911f,-94.998f, 489.911f,28.002f, 490.911f,88.002f, 486.911f,203.002f, 477.911f,252.001f, 464.910f,310.001f, 460.910f};

void directVec2(int nowPos,int newPos,int* dx,int* dy){
    *dx = (int)(arr[newPos*2] - arr[nowPos*2] + 0.5f);  // f2的差值
    *dy = (int)(arr[newPos*2+1] - arr[nowPos*2+1] + 0.5f);  // f1的差值
}

void directVec_correct(int nowPos,int newPos,int* dx,int* dy){
    *dx = (int)arr[newPos*2] - (int)arr[nowPos*2];
    *dy = (int)arr[newPos*2+1] - (int)arr[nowPos*2+1];
}

int nowPos = 25;


void resetPianoPos(int pos_num){
    uint8_t keycode[6] = {HID_KEY_GRAVE, 0, 0, 0, 0, 0};
    
    keyPressed(keycode);
    vTaskDelay(pdMS_TO_TICKS(50));
    keyReleased();
    vTaskDelay(pdMS_TO_TICKS(50));
    switch(pos_num){
        case 0:
        nowPos = 9;
        keyInput("setpos -33.0 51.0 66.0;setang 52.000099 -0.792107 0.0");
        break;
        case 1:
        nowPos = 27;
        keyInput("setpos -33.0 10.0 66.0;setang 51.472099 -0.968099 0.0");
        break;
        case 2:
        nowPos = 44;
        keyInput("setpos -33.0 -29.0 66.0;setang 51.296150 0.351902 0.0");
        break;
        default:
        nowPos = 27;
        keyInput("setpos -33.0 10.0 66.0;setang 51.472099 -0.968099 0.0");
        break;
    }
    vTaskDelay(pdMS_TO_TICKS(50));
    keycode[0] = HID_KEY_ENTER;
    keyPressed(keycode);
    vTaskDelay(pdMS_TO_TICKS(50));
    keyReleased();
    vTaskDelay(pdMS_TO_TICKS(50));
    keycode[0] = HID_KEY_GRAVE;
    keyPressed(keycode);
    vTaskDelay(pdMS_TO_TICKS(50));
    keyReleased();
    vTaskDelay(pdMS_TO_TICKS(2000));
}


void mouseMoveSmooth(int16_t dx, int16_t dy) {
    const uint8_t total_steps = 13;
    const uint8_t step_delay = 13;

    int step_x = dx / total_steps;
    int step_y = dy / total_steps;
    int remainder_x = dx % total_steps;
    int remainder_y = dy % total_steps;

    for (uint8_t i = 0; i < total_steps; i++) {
        int move_x = step_x;
        int move_y = step_y;
        if(i==0)
        {
            move_x += remainder_x;
            move_y += remainder_y;
        }
        
        mouseMove((int8_t)move_x, (int8_t)move_y);
        vTaskDelay(pdMS_TO_TICKS(step_delay));
    }
}

void mouseMoveSmoothfast(int16_t dx, int16_t dy) {
    const int8_t max_step = 127;
    
    while (dx != 0 || dy != 0) {
        int8_t step_x = (dx > max_step) ? max_step : (dx < -max_step) ? -max_step : dx;
        int8_t step_y = (dy > max_step) ? max_step : (dy < -max_step) ? -max_step : dy;
        
        mouseMove(step_x, step_y);
        
        dx -= step_x;
        dy -= step_y;
        vTaskDelay(pdMS_TO_TICKS(20));
    }
}
void gotoC_direct(int newPos){
    if(newPos<0 || newPos>88||newPos==nowPos){
        return;
    }
    int dx,dy;
    directVec_correct(nowPos,newPos,&dx,&dy);
    mouseMoveSmoothfast(dx,dy);
    nowPos = newPos;
}

void playSequence(NoteEvent events[], int event_count) {
    if (event_count == 0) return;
    
    int64_t sequence_start_time = esp_timer_get_time();
    
    printf("[SEQ] 开始播放序列，共 %d 个事件\n", event_count);
    
    for (int i = 0; i < event_count; i++) {
        NoteEvent event = events[i];
        
        // 等待到指定时间点
        int64_t target_time_us = sequence_start_time + (event.time_point * 1000);
        int64_t current_time_us;
        
        gotoC_direct(event.note);  // 直接goto，不需要延迟统一
        do {
            current_time_us = esp_timer_get_time();
            int64_t remaining_us = target_time_us - current_time_us;
            // 短暂延迟避免忙等待消耗CPU
            if (remaining_us > 20000) {  // 改为5ms
                vTaskDelay(pdMS_TO_TICKS(18));  // 更长的延迟让IDLE有更多时间运行
            } else if (remaining_us > 10000) {
                vTaskDelay(pdMS_TO_TICKS(8));
            } else if (remaining_us > 1000) {
                // 对于非常短的等待，使用微秒级延迟
                vTaskDelay(pdMS_TO_TICKS(1));
            }
        } while (current_time_us < target_time_us);
        
        mouseClick(TU_BIT(0)); // 左键点击
        vTaskDelay(pdMS_TO_TICKS(30));// 保持15ms

        mouseClick(0); // 释放左键
        vTaskDelay(pdMS_TO_TICKS(150));// 保持15ms
    }
    printf("[SEQ] 序列播放完成\n");
}




int64_t lasttime_us = 0;
void gotoC(int newPos,int delayMs){
    if(newPos<0 || newPos>87){
        return;
    }
    int dx,dy;
    directVec_correct(nowPos,newPos,&dx,&dy);
    mouseMoveSmooth(dx,dy);// 169ms
    vTaskDelay(pdMS_TO_TICKS(delayMs));// X ms


    int64_t newtime_us = esp_timer_get_time();
    int64_t elapsed_us = newtime_us - lasttime_us;
    lasttime_us = newtime_us;
    printf("realDuration: %lld ms\n", elapsed_us / 1000);
    printf("intendedDuration: %d ms\n", 169 + delayMs + 30);
    int64_t err = 199 + delayMs-(elapsed_us / 1000);
    printf("err: %lld ms\n" , err);


    vTaskDelay(pdMS_TO_TICKS((err>0?err:0)));
    mouseClick(TU_BIT(0)); // 左键点击
    vTaskDelay(pdMS_TO_TICKS(15));// 保持15ms
    mouseClick(0); // 释放左键
    vTaskDelay(pdMS_TO_TICKS(15));// 保持15ms
    // total: 169 + X + 30 ms = 199 + X ms
    nowPos = newPos;
}