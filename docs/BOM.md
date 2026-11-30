# BOM — giá tham khảo (USD, AliExpress/JLCPCB, 2026-11)

Ship về VN: AliExpress ~2–3 tuần; hàng "tháo máy" (flex, trackpad) mua nhiều hơn cần 20–30%
để dự phòng hàng lỗi.

| # | Linh kiện | Thông số | Số lượng | ~USD/tổng | Nguồn |
|---|---|---|---|---|---|
| 1 | Raspberry Pi Zero 2 W | không header | 1 | 17–22 | AliExpress (Shopee VN bị kẹt giá ~700k–1tr VND, so sánh trước khi mua) |
| 2 | Panel LCD trơn 4" 720×720 | ST7701, IPS, DPI interface, không touch | 1 | 8–14 | AliExpress/Taobao — từ khóa "4 inch 720*720 ST7701" |
| 3 | Flex bàn phím BlackBerry 9900 | tháo máy, kèm FPC nếu may | 2 (dự phòng) | 8–10 | AliExpress/eBay — "BlackBerry 9900 keypad flex" |
| 4 | Trackpad quang 9900 (Avago ADBS-A320) | tháo máy, kèm flex | 2 (dự phòng) | 6–8 | AliExpress/eBay — "BlackBerry 9900 optical trackpad" |
| 5 | RP2040-Zero module | Waveshare, hàn thủ công được nhờ pads castellated | 1 | 2.5–4 | AliExpress |
| 6 | IP5306 + holder BL-5C + pin BL-5C | nguồn 5V 2A, sạc USB-C 1A | 1 bộ | 5–7 | Shopee VN / AliExpress |
| 7 | Hub USB SL2.1A + USB-A ×2 | USB 2.0 | 1 | 1.5 | JLCPCB parts / LCSC |
| 8 | FPC connector 0.3mm | đúng pitch flex phím và trackpad (đo khi có hàng) | 4 | 3–5 | LCSC / AliExpress |
| 9 | LDO 1.8V (XC6206P182) + SMD misc | cấp DVDD trackpad, pull-up I2C 3k | 1 bộ | 1 | LCSC |
| 10 | PCB 2 lớp ×2 | board phím ~70×40mm, carrier pogo ~65×30mm | 5 mỗi loại | 6–10 | JLCPCB |
| 11 | Pogo pin ~36 chân | series P75 hoặc P50, đầu nhọn/gọt, gold | 40 (dự phòng) | 4–6 | AliExpress/LCSC — "pogo pin P75" |
| 12 | Case 3D print | FDM, tham chiếu STL HackberryPi_Zero | 1 | 6–10 | dịch vụ in 3D VN |
| 13 | SD 16–32GB + micro-USB breakout (OTG) + dây, ốc | — | 1 bộ | 8–10 | Shopee VN |

**Tổng ước tính: $70–85** (so với bản lắp sẵn $135–165 trên Elecrow/Tindie).

Mua dư mục 3–4 là bắt buộc: flex/trackpad tháo máy tỷ lệ chết đến tay cao và hàn FPC
0.3mm dễ hỏng flex.
