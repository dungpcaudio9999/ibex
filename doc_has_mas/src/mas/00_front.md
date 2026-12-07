---
title: "Ibex (CHERIoT) – Micro-Architecture Specification (MAS)"
subtitle: "Đặc tả vi kiến trúc của ibex_top và toàn bộ module con"
date: "07/12/2026"
lang: vi-VN
---

# Quản lý tài liệu

| Trường | Giá trị |
|---|---|
| IP | Ibex RISC-V 32-bit CPU, biến thể dual-ISA RV32I / CHERIoT |
| Top module | `ibex_top` (`rtl/ibex_top.sv`) |
| Loại tài liệu | MAS (Micro-Architecture Specification) |
| Baseline RTL | Repository `dungpcaudio9999/ibex`, commit `8b8ee08`, thư mục `rtl/` (25 816 dòng SystemVerilog) |
| Tài liệu cấp trên | `Ibex_HAS.docx` (Hardware Architecture Specification) |
| Phương pháp | Trích xuất ngược (reverse engineering) từ RTL. Mọi tên signal, parameter, state, instance được giữ nguyên như trong source |
| Trạng thái | Draft 0.2 |

**Lịch sử revision**

| Revision | Ngày | Mô tả |
|---|---|---|
| 0.1 | 05/12/2026 | Bản tổng quan đầu tiên |
| 0.2 | 07/12/2026 | Viết lại toàn bộ: phân tích chi tiết từng module, sơ đồ khối draw.io cho mỗi khối, bảng logic điều khiển, FSM, timing, danh sách thanh ghi |

# Hướng dẫn đọc tài liệu

## Mục tiêu

MAS mô tả thiết kế ở mức đủ chi tiết để một kỹ sư RTL có thể:

1. Hiểu chức năng, datapath và logic điều khiển của từng module trong `ibex_top`.
2. Hiện thực lại một thiết kế tương đương về hành vi theo chu kỳ (cycle-equivalent) tại các interface của từng module.
3. Lập kế hoạch verification theo từng khối, dựa trên các bất biến (invariant) và corner case được nêu.

HAS mô tả hành vi quan sát từ bên ngoài (ISA, CSR, interface của `ibex_top`). MAS mô tả cách hiện thực bên trong. Khi có mâu thuẫn, RTL là nguồn chân lý.

## Cấu trúc một chương module

Mỗi module được trình bày theo cùng một khung, tương ứng với các mục *Architecture*, *Detailed functional behavior* và *RTL implementation contract* của template `VLSIT_ASIC_IP_Design_Specification_Template.md`:

| Mục | Nội dung |
|---|---|
| Chức năng | Vai trò của module trong pipeline, điều kiện generate |
| Parameter | Parameter của module và tác động lên phần cứng |
| Interface | Nhóm port theo chức năng, giao thức handshake |
| Sơ đồ khối | Datapath và logic điều khiển, có tên signal/instance thật |
| Vi kiến trúc chi tiết | Phương trình logic, bảng chọn mux, bảng giải mã |
| FSM | Sơ đồ trạng thái, bảng chuyển trạng thái, output theo trạng thái |
| Thanh ghi | Danh sách flop: tên, độ rộng, giá trị reset, điều kiện enable |
| Timing | Waveform các transaction chính |
| Lỗi và corner case | Các trường hợp đặc biệt RTL xử lý |
| Bảng port | Trích tự động từ RTL |

## Quy ước sơ đồ

Tất cả sơ đồ được vẽ ở dạng `.drawio` (thư mục `diagrams/`) và render bằng engine draw.io chính thức. Sơ đồ dùng nét đen trên nền trắng:

| Ký hiệu | Ý nghĩa |
|---|---|
| Hộp trắng, viền đen | Logic tổ hợp hoặc module con |
| Hộp xám nhạt | Flip-flop / thanh ghi pipeline (có clock) |
| Hộp viền đậm | RAM / mảng lưu trữ |
| Hình thang | Multiplexer |
| Viền nét đứt | Logic tùy chọn, chỉ tồn tại với một giá trị parameter |
| Khung xám có tiêu đề | Ranh giới module |
| Mũi tên hai đầu | Interface request/response |
| Đường nét đứt | Đường hồi tiếp (feedback) hoặc tín hiệu phụ |
| Gạch chéo kèm số | Độ rộng bus |
| Hình elip | State của FSM (elip xám, viền đậm: state reset) |

## Quy ước viết

- `signal_q`: output của flop. `signal_d`: next-state. `_i`/`_o`: port vào/ra. `_n` ở cuối tên reset: active-low.
- Bảng "Thanh ghi" ghi giá trị reset theo `rst_ni` bất đồng bộ (async active-low), trừ khi ghi chú khác.
- "Chu kỳ ID/EX" là chu kỳ lệnh đang ở ID stage. ID và EX là cùng một stage trong Ibex.
- Các mục không xác định được từ RTL được ghi `TBD`.
