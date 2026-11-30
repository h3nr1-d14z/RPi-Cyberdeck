/*
 * trackpad.c — remap v2 cho RPi-Cyberdeck (chỉ đổi chân GPIO so với bản gốc).
 * Nguồn: ZitaoTech/BB9900-USB-keyboard (MIT) — giữ nguyên notice gốc khi fork.
 * Đổi: SHUTDOWN GP24->GP28, MOTION GP22->GP26, RESET GP16->GP27,
 *      BLK_KBD GP25->GP0, BLK_TP GP0->GP29 (ly do: chi dung 20 chan edge
 *      cua module RP2040-Zero; GP16 bi WS2812 on-board chiem).
 */
#include "trackpad.h"

/* QMK API drift (2024 -> master): GPIO/I2C helpers doi ten */
#define setPinOutput    gpio_set_pin_output
#define setPinInputHigh gpio_set_pin_input_high
#define writePinHigh    gpio_write_pin_high
#define writePinLow     gpio_write_pin_low
#define i2c_writeReg    i2c_write_register
#define i2c_readReg     i2c_read_register


#define Trackpad_ADDR 0x3B


#define REG_PID    0x00
#define REG_REV    0x01
#define REG_MOTION 0x02

#define REG_DELTA_X 0x03
#define REG_DELTA_Y 0x04

#define pin_TP_SHUTDOWN GP28
#define pin_TP_MOTION GP26
#define pin_TP_RESET GP27
#define pin_BLK_KBD GP0
#define pin_BLK_TP GP29

#define BIT_MOTION_MOT (1 << 7)

#define trackpad_timeout 100

/* Flag mode ma keymap.c tham chieu qua extern. Ban goc ZitaoTech khong kem
 * dinh nghia trong source cong bo -> khong link. Logic theo README goc:
 * Ctrl = x2, Alt = /2, CapsLock = trackpad lam scroll wheel. */
bool isScrollMode = false;
bool isBoostMode  = false;
bool isSlowMode   = false;


void pointing_device_init(void) {
    i2c_init();
    wait_ms(10);

    setPinOutput(pin_TP_SHUTDOWN);
    writePinLow(pin_TP_SHUTDOWN);

    setPinInputHigh(pin_TP_MOTION);

    setPinOutput(pin_TP_RESET);
    writePinLow(pin_TP_RESET);
    wait_ms(100);
    writePinHigh(pin_TP_RESET);
}


uint8_t read_register8(uint8_t reg) {
    uint8_t val;
    i2c_writeReg(TRACKPAD_WRITE, reg, NULL, 0, trackpad_timeout);
    i2c_readReg(TRACKPAD_READ, reg, &val, 1, trackpad_timeout);
    return val;
}

bool pointing_device_task(void) {
    const uint8_t ifmotion = read_register8(REG_MOTION);
    
    if ( ifmotion & BIT_MOTION_MOT) {
        int8_t y =  read_register8(REG_DELTA_X);
        int8_t x =  read_register8(REG_DELTA_Y);
        

        x = ((x < 127) ? x : (x - 256)) * 2.0;
        y = ((y < 127) ? y : (y - 256)) * 2.0;

        if (isSlowMode)  { x /= 2; y /= 2; }
        if (isBoostMode) { x *= 2; y *= 2; }

        report_mouse_t currentReport = pointing_device_get_report();
        if (isScrollMode) {
            currentReport.v = y;   /* scroll wheel doc */
            currentReport.x = 0;
            currentReport.y = 0;
        } else {
            currentReport.x = x;
            currentReport.y = y;
        }
        pointing_device_set_report(currentReport);
    }
    return pointing_device_send();
}
