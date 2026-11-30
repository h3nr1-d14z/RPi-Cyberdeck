// MIT License
//Copyright (c) 2023 ZitaoTech
//
// config.h — remap v2 cho RPi-Cyberdeck (thay keyboards/bb9900/config.h).
// Đổi so với gốc:
//   I2C1 SCL GP23 -> GP27, SDA GP18 -> GP26  (GP18/GP23 chỉ là pad hàn đáy RP2040-Zero;
//                                            GP26/GP27 là cặp I2C1 duy nhất còn trên viền)
//   Backlight PWM: PWMD4/kênh B (GP25) -> PWMD0/kênh A (GP0 = slice 0, kênh A)
//   Bỏ RP2040_BOOTLOADER_DOUBLE_TAP_RESET_LED GP25 (không ra viền module)

#pragma once


#define DEBOUNCE 15                                  //debounce time set to 15ms


#define I2C_DRIVER I2CD1
#define I2C1_SDA_PIN GP26
#define I2C1_SCL_PIN GP27
#define I2C1_CLOCK_SPEED 100000

#define RP2040_BOOTLOADER_DOUBLE_TAP_RESET
#define RP2040_BOOTLOADER_DOUBLE_TAP_RESET_TIMEOUT 500U

#define BACKLIGHT_PWM_DRIVER PWMD0
#define BACKLIGHT_PWM_CHANNEL RP2040_PWM_CHANNEL_A
