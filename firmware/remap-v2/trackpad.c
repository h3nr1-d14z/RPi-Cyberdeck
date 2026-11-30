/*
 * trackpad.c — remap v2 cho RPi-Cyberdeck.
 * Nguồn: ZitaoTech/BB9900-USB-keyboard (MIT) — giữ nguyên notice gốc khi fork.
 *
 * Đổi so với gốc:
 *  - Chân: RESET GP16 -> GP28. I2C nằm ở config.h (GP26/GP27).
 *  - Bỏ SHUTDOWN và MOTION khỏi MCU: SHTDWN (flex pin 13) nối cứng GND trên PCB
 *    (bản gốc cũng chỉ giữ nó low); MOTION (pin 10) bản gốc set input nhưng không bao giờ
 *    đọc — firmware poll REG_MOTION qua I2C. Hai chân này được dùng cho I2C.
 *  - Sửa toán delta: bản gốc ép (x<127?x:x-256)*2.0 vào int8_t -> +127 lật dấu, |d|>=64 tràn.
 *    Giờ tính int16 rồi clamp ±127.
 *  - Scroll (CapsLock) có bộ chia để không cuộn quá nhanh; thêm cuộn ngang.
 *  - Kiểm tra trạng thái I2C: lỗi bus -> coi như không có chuyển động.
 */
#include "trackpad.h"

#define REG_PID    0x00
#define REG_REV    0x01
#define REG_MOTION 0x02

#define REG_DELTA_X 0x03
#define REG_DELTA_Y 0x04

#define pin_TP_RESET GP28

#define BIT_MOTION_MOT (1 << 7)

#define trackpad_timeout 100

#define TP_GAIN     2   /* hệ số mặc định của bản gốc (x2.0) */
#define SCROLL_DIV  16  /* số đơn vị delta cho 1 nấc cuộn */

/* Flag mode mà keymap.c tham chiếu qua extern. Bản gốc ZitaoTech không kèm
 * định nghĩa trong source công bố -> không link. Logic theo README gốc:
 * Ctrl = x2, Alt = /2, CapsLock = trackpad làm scroll wheel. */
bool isScrollMode = false;
bool isBoostMode  = false;
bool isSlowMode   = false;

static int16_t scroll_acc_v = 0;
static int16_t scroll_acc_h = 0;

void pointing_device_init(void) {
    i2c_init();
    wait_ms(10);

    gpio_set_pin_output(pin_TP_RESET);
    gpio_write_pin_low(pin_TP_RESET);
    wait_ms(100);
    gpio_write_pin_high(pin_TP_RESET);
    wait_ms(10);
}

/* Giữ nguyên trình tự gốc (ghi địa chỉ thanh ghi rồi đọc) vì đã chạy thật trên A320.
 * Trả 0 khi lỗi bus: REG_MOTION = 0 -> không có chuyển động. */
uint8_t read_register8(uint8_t reg) {
    uint8_t val = 0;
    if (i2c_write_register(TRACKPAD_WRITE, reg, NULL, 0, trackpad_timeout) != I2C_STATUS_SUCCESS) return 0;
    if (i2c_read_register(TRACKPAD_READ, reg, &val, 1, trackpad_timeout) != I2C_STATUS_SUCCESS) return 0;
    return val;
}

static int8_t clamp8(int16_t v) {
    return (int8_t)(v > 127 ? 127 : (v < -127 ? -127 : v));
}

bool pointing_device_task(void) {
    const uint8_t ifmotion = read_register8(REG_MOTION);

    if (ifmotion & BIT_MOTION_MOT) {
        /* Hoán đổi trục X/Y có chủ ý theo hướng lắp trackpad của bản gốc —
         * kiểm tra lại hướng khi lắp vào vỏ của mình (docs/trackpad.md). */
        int16_t y = (int8_t)read_register8(REG_DELTA_X);
        int16_t x = (int8_t)read_register8(REG_DELTA_Y);

        x *= TP_GAIN; y *= TP_GAIN;
        if (isSlowMode)  { x /= 2; y /= 2; }
        if (isBoostMode) { x *= 2; y *= 2; }

        report_mouse_t currentReport = pointing_device_get_report();
        if (isScrollMode) {
            scroll_acc_v += y;
            scroll_acc_h += x;
            currentReport.v = clamp8(scroll_acc_v / SCROLL_DIV);
            currentReport.h = clamp8(scroll_acc_h / SCROLL_DIV);
            scroll_acc_v %= SCROLL_DIV;
            scroll_acc_h %= SCROLL_DIV;
            currentReport.x = 0;
            currentReport.y = 0;
        } else {
            scroll_acc_v = scroll_acc_h = 0;   /* khong mang phan du sang lan scroll sau */
            currentReport.x = clamp8(x);
            currentReport.y = clamp8(y);
        }
        pointing_device_set_report(currentReport);
    }
    return pointing_device_send();
}
