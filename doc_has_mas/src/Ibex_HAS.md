---
title: "Ibex (CHERIoT) – Hardware Architecture Specification (HAS)"
subtitle: "Đặc tả kiến trúc phần cứng cho module ibex_top"
date: "05/12/2026"
lang: vi-VN
---

# Quản lý tài liệu

| Trường | Giá trị |
|---|---|
| IP | Ibex RISC-V 32-bit CPU core, biến thể có CHERIoT (Capability Hardware Enhanced RISC Instructions for IoT) |
| Top module | `ibex_top` (`rtl/ibex_top.sv`) |
| Loại tài liệu | HAS (Hardware Architecture Specification) |
| Baseline RTL | Repository `dungpcaudio9999/ibex`, commit `8b8ee08` |
| Trạng thái | Draft. Tài liệu được trích xuất ngược (reverse-engineered) từ RTL |
| Tài liệu đi kèm | `Ibex_MAS.docx` (Micro-Architecture Specification) |
| Cấu trúc | Theo `VLSIT_ASIC_IP_Design_Specification_Template.md` và `VLSIT_Commercial_HDS_Section_Guide.md` |

**Quy ước.** Chỉ có thể kiểm chứng những gì RTL mô tả. Những mục RTL không xác định được (ví dụ: tần số mục tiêu, diện tích, công suất) được ghi `TBD`. Những mục không áp dụng được ghi `N/A` kèm lý do. Tên signal, parameter và module được giữ nguyên như trong source.

**Lịch sử revision**

| Revision | Ngày | Mô tả |
|---|---|---|
| 0.1 | 05/12/2026 | Bản đầu tiên, trích xuất từ RTL tại commit `8b8ee08` |

# 1. Mục đích, phạm vi và bối cảnh sản phẩm

## 1.1 Mục đích và phạm vi

Tài liệu này đặc tả kiến trúc của `ibex_top`. Đây là wrapper cấp cao nhất của CPU Ibex. Wrapper này gồm `ibex_core`, register file, RAM của instruction cache (ICache), shadow core cho lockstep, khối TRVK (Temporal Revocation, kiểm tra thu hồi capability) và các mạch bảo vệ toàn vẹn (integrity) của bus.

Phạm vi gồm: tính năng, cấu hình bằng parameter, interface ngoài, clock/reset, mô hình ngoại lệ (exception) và ngắt (interrupt), debug, mô hình CSR (Control and Status Register) và các cơ chế bảo mật.

Ngoài phạm vi: `ibex_top_tracing` và `ibex_tracer` (chỉ dùng trong mô phỏng), testbench `dv/`, chi tiết vi kiến trúc. Chi tiết vi kiến trúc nằm trong MAS.

## 1.2 Giả định triển khai

- Ibex được tích hợp vào SoC (System on Chip) dưới dạng hart (hardware thread) đơn, chạy ở M-mode (Machine mode) và U-mode (User mode).
- Bộ nhớ lệnh và bộ nhớ dữ liệu được nối qua hai port bus riêng biệt. Bus dùng giao thức kiểu OBI (Open Bus Interface): `req/gnt/rvalid`.
- Debug Module (DM) tương thích với RISC-V External Debug Support nằm ngoài core. Địa chỉ của DM được cấu hình qua `DmBaseAddr`, `DmHaltAddr`, `DmExceptionAddr`.
- Khi dùng CHERIoT, hệ thống phải cung cấp một bit tag cho mỗi capability 64 bit trên data bus, và một bộ nhớ chứa revocation bitmap cho TRVK.

## 1.3 Tóm tắt tính năng

| ID | Tính năng | Điều khiển |
|---|---|---|
| F-01 | ISA (Instruction Set Architecture) cơ sở RV32I, hoặc RV32E (16 thanh ghi) | `RV32E` |
| F-02 | Dual base ISA: RV32I/CHERIoT, chuyển đổi khi chạy (runtime) qua `cheriot_enable_i` | `BaseIsa = BaseIsaRV32IorCHERIoT` |
| F-03 | Extension M (nhân/chia): None / Slow / Fast / SingleCycle | `RV32M` |
| F-04 | Extension B (bit manipulation): None / Balanced / OTEarlGrey / Full | `RV32B` |
| F-05 | Extension nén: Zca, Zcb, Zcmp | `RV32ZC` |
| F-06 | Pipeline 2 stage (IF, ID/EX), hoặc 3 stage khi bật writeback stage | `WritebackStage` |
| F-07 | Branch target ALU riêng, static branch predictor | `BranchTargetALU`, `BranchPredictor` |
| F-08 | Instruction cache 4 KiB, 2-way, line 64 bit, tùy chọn ECC và scrambling | `ICache`, `ICacheECC`, `ICacheScramble` |
| F-09 | PMP (Physical Memory Protection) tối đa 16 region, hỗ trợ ePMP (`mseccfg`) | `PMPEnable`, `PMPNumRegions`, `PMPGranularity` |
| F-10 | Hardware performance counter (`mhpmcounter`) | `MHPMCounterNum`, `MHPMCounterWidth` |
| F-11 | Debug theo RISC-V Debug Spec, trigger/hardware breakpoint | `DbgTriggerEn`, `DbgHwBreakNum` |
| F-12 | Security hardening: lockstep, dummy instruction, ECC register file, MuBi (Multi-Bit encoding) | `SecureIbex` |
| F-13 | Integrity bus: SECDED (Single Error Correction, Double Error Detection) 39/32 trên dữ liệu bus | `MemECC` |
| F-14 | Kiểm tra revocation capability trên đường load (TRVK) | `CheriotRevBitmap*` |
| F-15 | Interrupt: software, timer, external, 15 fast interrupt, NMI (Non-Maskable Interrupt) | Cố định |
| F-16 | RVFI (RISC-V Formal Interface) cho verification | Define `RVFI` |

## 1.4 Ứng dụng

Ibex phù hợp với microcontroller nhúng diện tích nhỏ, Root of Trust (ví dụ OpenTitan) và thiết bị IoT (Internet of Things). Ở các ứng dụng IoT, CHERIoT bổ sung memory safety ở mức phần cứng: kiểm tra bounds, permission và thu hồi (revocation) con trỏ.

# 2. Tài liệu tham chiếu và thứ tự ưu tiên

## 2.1 Tài liệu tham chiếu

| Tài liệu | Áp dụng |
|---|---|
| The RISC-V Instruction Set Manual, Volume I: Unprivileged ISA | RV32I/E, M, C (Zca/Zcb/Zcmp), B |
| The RISC-V Instruction Set Manual, Volume II: Privileged Architecture | M/U mode, CSR, PMP, interrupt |
| RISC-V Smepmp (ePMP) | `mseccfg` |
| RISC-V External Debug Support 0.13.2 | Debug mode, `dcsr`, `dpc`, trigger |
| CHERIoT ISA Specification v1.0 | Định dạng capability, lệnh CHERIoT, SCR (Special Capability Register) |
| Tài liệu Ibex trong `doc/` | Hành vi tham chiếu của lowRISC Ibex |

## 2.2 Nguồn chân lý (source of truth)

RTL trong `rtl/` là nguồn chân lý. Khi tài liệu này mâu thuẫn với RTL, RTL được ưu tiên, và tài liệu phải được sửa lại.

# 3. Kiến trúc tổng thể

## 3.1 Sơ đồ khối

![Sơ đồ khối ibex_top](../diagrams/top_level.png){width=100%}

## 3.2 Trách nhiệm của từng khối

| Khối | Instance | Trách nhiệm |
|---|---|---|
| Core clock gate | `core_clock_gate_i` (`prim_clock_gating`) | Gate clock của core khi core idle (WFI). Clock được bật lại khi có interrupt, NMI hoặc debug request |
| CPU core | `u_ibex_core` (`ibex_core`) | Pipeline IF/ID/EX/WB, LSU, CSR, PMP, controller, CHERIoT EX |
| Register file | `gen_regfile_ff/fpga/latch` | 2 port đọc, 1 port ghi. Dùng chung cho dữ liệu 32 bit và capability (35 bit, `REGCAP_W`) |
| ICache RAMs | `gen_rams` | `IC_NUM_WAYS` = 2 tag RAM và 2 data RAM, có thể scrambled (`prim_ram_1p_scr`) |
| Scramble key | `gen_scramble` | Lưu key/nonce, tạo `scramble_req_o` khi FENCE.I yêu cầu key mới |
| Lockstep | `gen_lockstep.u_ibex_lockstep` | Shadow core chạy trễ `LockstepOffset` chu kỳ. Output của shadow core được so sánh với core chính |
| TRVK | `gen_cheriot_trvk` (`ibex_trvk`) | Chặn trên đường data giữa core và bus. Khi load capability, tra cứu revocation bitmap để xóa tag nếu capability đã bị thu hồi |
| MemECC | `gen_mem_rdata_ecc`, `gen_mem_wdata_ecc` | Kiểm tra `*_rdata_intg_i` và tạo `data_wdata_intg_o` (SECDED 39/32 inverted) |
| Alert | — | Tổng hợp alert từ core và lockstep thành `alert_minor_o`, `alert_major_internal_o`, `alert_major_bus_o` |

## 3.3 Luồng xử lý (dataflow)

1. Khi `fetch_enable_i == IbexMuBiOn` và reset đã được nhả, IF stage fetch lệnh từ `{boot_addr_i[31:8], 8'h80}`.
2. Lệnh đi qua prefetch buffer (hoặc ICache), compressed decoder, rồi vào ID stage để decode và đọc register file.
3. EX block (ALU, MultDiv, CHERIoT EX) tính kết quả. Lệnh load/store tạo request qua LSU, sau đó qua TRVK (nếu có) để ra data bus.
4. Kết quả được ghi lại register file, trực tiếp hoặc qua WB stage.
5. Exception và interrupt được controller xử lý. Controller cập nhật CSR và nhảy tới `mtvec`.

## 3.4 Bất biến (invariant)

- INV-01: Lệnh retire theo đúng thứ tự chương trình (in-order). Không có hai lệnh cùng ghi register file trong một chu kỳ.
- INV-02: Data bus có tối đa `MaxOutstandingDSideAccesses = 2` request đang chờ response.
- INV-03: Khi `SecureIbex = 1`, mọi output của core chính đều được shadow core so sánh, sau khi qua giai đoạn khởi động lockstep.

# 4. Tham số (parameter) và cấu hình

## 4.1 Parameter của `ibex_top`

| Parameter | Kiểu | Mặc định | Mô tả |
|---|---|---|---|
| `BaseIsa` | `base_isa_e` | `BaseIsaRV32I` | `BaseIsaRV32IorCHERIoT` cho phép chuyển RV32I/CHERIoT khi chạy |
| `RV32E` | bit | 0 | 1: chỉ có 16 thanh ghi x0–x15 |
| `RV32M` | `rv32m_e` | `RV32MFast` | `RV32MNone`, `RV32MSlow`, `RV32MFast`, `RV32MSingleCycle` |
| `RV32B` | `rv32b_e` | `RV32BNone` | `RV32BBalanced`, `RV32BOTEarlGrey`, `RV32BFull` |
| `RV32ZC` | `rv32zc_e` | `RV32ZcaZcbZcmp` | `RV32Zca`, `RV32ZcaZcb`, `RV32ZcaZcmp`, `RV32ZcaZcbZcmp` |
| `RegFile` | `regfile_e` | `RegFileFF` | `RegFileFF`, `RegFileFPGA`, `RegFileLatch` |
| `BranchTargetALU` | bit | 0 | ALU riêng để tính địa chỉ branch |
| `WritebackStage` | bit | 0 | Thêm WB stage (pipeline 3 stage) |
| `ICache` | bit | 0 | Bật instruction cache |
| `ICacheECC` | bit | 0 | ECC cho tag/data RAM của ICache |
| `ICacheScramble` | bit | 0 | Scramble RAM của ICache bằng PRINCE |
| `ICacheScrNumPrinceRoundsHalf` | int | 2 | Số round PRINCE (nửa) |
| `ICacheTweakInfection` | bit | `SecureIbex` | Tweak infection cho scrambling |
| `BranchPredictor` | bit | 0 | Static branch predictor |
| `PMPEnable` | bit | 0 | Bật PMP |
| `PMPGranularity` | int | 0 | Granularity G (region tối thiểu là 2^(G+2) byte) |
| `PMPNumRegions` | int | 4 | Số region (tối đa 16) |
| `PMPRstCfg`, `PMPRstAddr`, `PMPRstMsecCfg` | struct/array | `PmpCfgRst`… | Giá trị reset của PMP CSR |
| `MHPMCounterNum` | int | 0 | Số HPM (Hardware Performance Monitor) counter (tối đa 10 qua RVFI) |
| `MHPMCounterWidth` | int | 40 | Độ rộng HPM counter |
| `DbgTriggerEn` | bit | 0 | Bật trigger module |
| `DbgHwBreakNum` | int | 1 | Số hardware breakpoint |
| `SecureIbex` | bit | 0 | Bật lockstep, `ResetAll`, dummy instruction, ECC register file cho lockstep, MuBi |
| `LockstepOffset` | int | 1 | Độ trễ của shadow core, tính bằng chu kỳ |
| `MemECC` | bit | `SecureIbex` | Integrity bit cho bus |
| `MemDataWidth` | int | 39 / 32 | Phụ thuộc `MemECC` |
| `CheriotRevBitmapAddrWidth` | int | 11 | Độ rộng không gian địa chỉ (byte) của revocation bitmap |
| `CheriotRevBitmapBaseAddr` | int | 0 | Địa chỉ cơ sở của revocation bitmap |
| `RndCnstLfsrSeed/Perm` | — | Default | Hằng số ngẫu nhiên cho LFSR (Linear Feedback Shift Register) của dummy instruction |
| `RndCnstIbexKey/Nonce` | 128/64 bit | Default | Key và nonce mặc định cho scrambling |
| `DmBaseAddr` | int | `0x1A110000` | Base address của Debug Module |
| `DmAddrMask` | int | `0x00000FFF` | Mask cho vùng DM |
| `DmHaltAddr` | int | `0x1A110800` | Địa chỉ nhảy tới khi vào debug mode |
| `DmExceptionAddr` | int | `0x1A110808` | Địa chỉ nhảy tới khi có exception trong debug mode |
| `CsrMvendorId`, `CsrMimpId` | 32 bit | 0 | Giá trị của `mvendorid`, `mimpid` |

## 4.2 Localparam suy ra trong `ibex_top`

| Localparam | Giá trị | Ý nghĩa |
|---|---|---|
| `Lockstep` | `SecureIbex` | Tạo shadow core |
| `ResetAll` | `Lockstep` | Reset mọi flip-flop, kể cả datapath |
| `DummyInstructions` | `SecureIbex` | Chèn dummy instruction ngẫu nhiên |
| `RegFileECC` | 0 | Không bật ECC chức năng cho register file |
| `RegFileLockstepECC` | `Lockstep` | ECC cho register file, dùng cho so sánh lockstep |
| `RegFileDataEccWidth` | 39 | 32 bit dữ liệu + 7 bit ECC |
| `RegFileCapEccWidth` | `REGCAP_W + 7` = 42 | Capability + ECC |

## 4.3 Ràng buộc cấu hình

- `SecureIbex = 1` yêu cầu `RV32M != RV32MNone` (assertion `IllegalParamSecure` trong `ibex_core`).
- Khi `BaseIsa = BaseIsaRV32IorCHERIoT` và `cheriot_enable_i == IbexMuBiOn`, decoder giới hạn ở 16 thanh ghi, tương đương RV32E (`CheriLimit16Regs`).
- `PMPNumRegions <= PMP_MAX_REGIONS` (16).

## 4.4 Cấu hình tham chiếu

File `ibex_configs.yaml` định nghĩa các cấu hình chuẩn (ví dụ `small`, `opentitan`, `maxperf`). Các cấu hình này được dùng cho synthesis và verification. Người tích hợp nên chọn một trong các cấu hình đã được verify.

# 5. Interface ngoài

## 5.1 Danh mục interface

| Interface | Giao thức | Chiều |
|---|---|---|
| Clock/Reset/DFT | Đồng bộ, reset active-low bất đồng bộ | In |
| Instruction bus | OBI-like, chỉ đọc, 32 bit | Master |
| Data bus | OBI-like, đọc/ghi, 32 bit + byte enable + tag | Master |
| Revocation bitmap bus | OBI-like, chỉ đọc | Master |
| Interrupt | Level-sensitive | In |
| Debug | `debug_req_i`, crash dump | In/Out |
| Scrambling | Key/nonce, request/valid | In/Out |
| Control/Alert | MuBi enable, alert, sleep | In/Out |
| Lockstep shadow | Output của shadow core | Out |
| ICache RAM config | `prim_ram_1p_pkg` cfg | In/Out |
| RVFI | Chỉ khi có define `RVFI` | Out |

## 5.2 Danh sách port

| Port | Chiều | Độ rộng | Mô tả |
|---|---|---|---|
| `clk_i` | in | 1 | Clock hệ thống |
| `rst_ni` | in | 1 | Reset active-low, bất đồng bộ |
| `test_en_i` | in | 1 | Bật mọi clock gate trong test mode |
| `scan_rst_ni` | in | 1 | Reset bypass cho scan (DFT, Design for Test) |
| `ram_cfg_icache_tag_i/o`, `ram_cfg_icache_data_i/o` | in/out | `IC_NUM_WAYS` × struct | Cấu hình macro RAM của ICache |
| `cheriot_enable_i` | in | 4 (MuBi) | Bật chế độ CHERIoT. Giá trị không hợp lệ gây `alert_major_internal_o` |
| `hart_id_i` | in | 32 | Giá trị `mhartid` |
| `boot_addr_i` | in | 32 | Base address khi boot. Lệnh đầu tiên ở `{boot_addr_i[31:8], 8'h80}` (256-byte aligned) |
| `trvk_heap_base_addr_i` | in | 32 | Base address của heap mà revocation bitmap bao phủ |
| `instr_req_o` | out | 1 | Request lệnh |
| `instr_gnt_i` | in | 1 | Grant |
| `instr_rvalid_i` | in | 1 | Response valid |
| `instr_addr_o` | out | 32 | Địa chỉ word-aligned |
| `instr_rdata_i` | in | 32 | Dữ liệu lệnh |
| `instr_rdata_intg_i` | in | 7 | ECC của `instr_rdata_i` |
| `instr_err_i` | in | 1 | Lỗi bus, gây instruction access fault |
| `data_req_o` | out | 1 | Request dữ liệu |
| `data_gnt_i` | in | 1 | Grant |
| `data_rvalid_i` | in | 1 | Response valid |
| `data_we_o` | out | 1 | 1 = ghi |
| `data_be_o` | out | 4 | Byte enable |
| `data_addr_o` | out | 32 | Địa chỉ word-aligned |
| `data_wdata_o` | out | 32 | Dữ liệu ghi |
| `data_wdata_intg_o` | out | 7 | ECC của dữ liệu ghi |
| `data_tag_o` | out | 1 | Tag capability khi store capability |
| `data_rdata_i` | in | 32 | Dữ liệu đọc |
| `data_rdata_intg_i` | in | 7 | ECC của dữ liệu đọc |
| `data_tag_i` | in | 1 | Tag capability khi load |
| `data_err_i` | in | 1 | Lỗi bus |
| `trvk_revbm_req_o/gnt_i/rvalid_i` | out/in/in | 1 | Handshake của revocation bitmap |
| `trvk_revbm_addr_o` | out | 32 | Địa chỉ trong bitmap |
| `trvk_revbm_rdata_i`, `trvk_revbm_rdata_intg_i`, `trvk_revbm_err_i` | in | 32/7/1 | Dữ liệu bitmap |
| `irq_software_i` | in | 1 | Machine software interrupt (MSIP) |
| `irq_timer_i` | in | 1 | Machine timer interrupt (MTIP) |
| `irq_external_i` | in | 1 | Machine external interrupt (MEIP) |
| `irq_fast_i` | in | 15 | Fast interrupt, `mip[30:16]` |
| `irq_nm_i` | in | 1 | Non-maskable interrupt |
| `scramble_key_valid_i` | in | 1 | Key mới hợp lệ |
| `scramble_key_i` | in | 128 | Key scrambling |
| `scramble_nonce_i` | in | 64 | Nonce scrambling |
| `scramble_req_o` | out | 1 | Yêu cầu key mới |
| `debug_req_i` | in | 1 | Yêu cầu vào debug mode |
| `crash_dump_o` | out | 160 | `current_pc`, `next_pc`, `last_data_addr`, `exception_pc`, `exception_addr` |
| `double_fault_seen_o` | out | 1 | Đã xảy ra double fault |
| `fetch_enable_i` | in | 4 (MuBi) | Cho phép fetch lệnh |
| `mcounteren_writable_i` | in | 4 (MuBi) | Cho phép ghi `mcounteren` |
| `alert_minor_o` | out | 1 | Lỗi có thể sửa được (ví dụ ICache ECC) |
| `alert_major_internal_o` | out | 1 | Lỗi nội bộ không khôi phục được |
| `alert_major_bus_o` | out | 1 | Lỗi integrity trên bus |
| `core_sleep_o` | out | 1 | Core đang ngủ (clock đã bị gate) |
| `lockstep_cmp_en_o` | out | 4 (MuBi) | Đang so sánh lockstep |
| `data_*_shadow_o`, `instr_*_shadow_o` | out | — | Request bus của shadow core, để so sánh ở cấp SoC |
| `rvfi_*` | out | — | Chỉ có khi define `RVFI` |

MuBi: `IbexMuBiOn = 4'b0101`, `IbexMuBiOff = 4'b1010`.

## 5.3 Giao thức bus (instruction, data, revocation bitmap)

![Timing của transaction OBI](../diagrams/obi_wave.png){width=95%}

| Quy tắc | Mô tả |
|---|---|
| P-01 | Master giữ `req` và các tín hiệu address phase ổn định cho tới khi nhận được `gnt` |
| P-02 | Address phase hoàn tất ở chu kỳ có `req && gnt` |
| P-03 | Response (`rvalid`) đến theo đúng thứ tự request, sớm nhất là chu kỳ sau grant |
| P-04 | `err` và `rdata` chỉ có ý nghĩa khi `rvalid = 1` |
| P-05 | Slave không được back-pressure response. Master luôn nhận `rvalid` |
| P-06 | Địa chỉ luôn word-aligned. Truy cập misaligned được LSU tách thành 2 transaction |
| P-07 | Khi `MemECC = 1`, `*_rdata_intg_i` phải là mã SECDED 39/32 inverted (`prim_secded_inv_39_32`) |
| P-08 | Truy cập capability (CHERIoT) gồm 2 word liên tiếp, aligned 8 byte. `data_tag_*` đi kèm |

## 5.4 Interrupt và event

| Nguồn | `mcause` | Ưu tiên (cao → thấp) |
|---|---|---|
| NMI (`irq_nm_i`, internal ECC) | `0x8000001F` | 1 |
| Fast `irq_fast_i[14:0]` | 16–30 | 2 (fast thấp có ưu tiên cao hơn) |
| External | 11 | 3 |
| Software | 3 | 4 |
| Timer | 7 | 5 |

`mtvec` hỗ trợ vectored mode. Interrupt là level-sensitive. Nguồn phát interrupt phải giữ tín hiệu cho tới khi software clear.

# 6. Clock, reset và power

## 6.1 Clock

- Chỉ có một clock domain là `clk_i`. Không có CDC (Clock Domain Crossing).
- Clock của core được gate bởi `prim_clock_gating`: `clock_en = core_busy | debug_req_i | irq_pending | irq_nm_i`. Với `SecureIbex`, `core_busy` là MuBi 4 bit.
- `test_en_i = 1` buộc clock gate luôn mở.

## 6.2 Reset

- `rst_ni` là reset active-low, assert bất đồng bộ. Người tích hợp phải đảm bảo de-assert đồng bộ với `clk_i`.
- Sau reset, controller đi qua `RESET → BOOT_SET → FIRST_FETCH`, với PC = `{boot_addr_i[31:8], 8'h80}`.
- Shadow core được reset riêng. Shadow core thoát reset sau `LockstepOffset` chu kỳ, rồi `lockstep_cmp_en_o` được bật.
- Với ICache, sau reset cache tự invalidate toàn bộ. Nếu `ICacheScramble = 1`, cache chờ `scramble_key_valid_i` trước.

## 6.3 Power

- Lệnh WFI đưa core vào `SLEEP`, `core_sleep_o = 1`. Core thức dậy khi có interrupt pending (kể cả khi interrupt bị mask), NMI hoặc debug request.
- Không có power domain riêng. UPF (Unified Power Format): `N/A`.

# 7. Mô hình lập trình (programming model)

## 7.1 Privilege và ISA

- Hỗ trợ M-mode và U-mode. Không có S-mode.
- `misa.MXL = 1` (RV32). `marchid = 22`.

## 7.2 CSR chính

| Địa chỉ | CSR | Ghi chú |
|---|---|---|
| `0x300` | `mstatus` | MIE, MPIE, MPP, MPRV, TW |
| `0x301` | `misa` | Read-only |
| `0x304` / `0x344` | `mie` / `mip` | Bit 3, 7, 11, 16–30 |
| `0x305` | `mtvec` | Base + mode |
| `0x306` | `mcounteren` | Ghi được khi `mcounteren_writable_i` = On |
| `0x30A`/`0x31A` | `menvcfg[h]` | |
| `0x320` | `mcountinhibit` | |
| `0x323–0x33F` | `mhpmevent3–31` | |
| `0x340–0x343` | `mscratch`, `mepc`, `mcause`, `mtval` | |
| `0x3A0–0x3A3` | `pmpcfg0–3` | Khi `PMPEnable` |
| `0x3B0–0x3BF` | `pmpaddr0–15` | |
| `0x747`/`0x757` | `mseccfg[h]` | ePMP: MML, MMWP, RLB |
| `0x7A0–0x7AA` | `tselect`, `tdata1–3`, `mcontext`, `mscontext` | Trigger |
| `0x7B0–0x7B3` | `dcsr`, `dpc`, `dscratch0/1` | Chỉ truy cập được trong debug mode |
| `0xB00`/`0xB02`… | `mcycle`, `minstret`, `mhpmcounterN[h]` | |
| `0xBC1`/`0xBC2` | `mshwm`, `mshwmb` | CHERIoT stack high-water mark |
| `0xBC4` | `cdbg_ctrl` | CHERIoT debug control |
| `0x7C0` | `cpuctrlsts` | Điều khiển ICache, dummy instruction, trạng thái double fault |
| `0xF11–0xF15` | `mvendorid`, `marchid`, `mimpid`, `mhartid`, `mconfigptr` | Read-only |

**CHERIoT SCR** (truy cập bằng lệnh `CSpecialRW`): `MTCC` (0x1C), `MTDC` (0x1D), `MSCRATCHC` (0x1E), `MEPCC` (0x1F), `ZTOPC` (0x1B), `DSCRATCHC1` (0x1A).

## 7.3 Trình tự khởi tạo của software

1. Thiết lập `mtvec` (hoặc `MTCC` khi CHERIoT bật).
2. Cấu hình PMP (`pmpaddr`, `pmpcfg`, `mseccfg`) nếu có dùng.
3. Bật interrupt trong `mie`, rồi set `mstatus.MIE`.
4. Nếu dùng ICache: bật qua `cpuctrlsts.icache_enable`. Sau khi sửa code, chạy `FENCE.I`.

# 8. Xử lý lỗi và khôi phục

| Loại | `mcause` | Hành vi |
|---|---|---|
| Instruction address misaligned | 0 | Exception |
| Instruction access fault (bus error, PMP) | 1 | Exception |
| Illegal instruction | 2 | Exception |
| Breakpoint (EBREAK) | 3 | Exception hoặc vào debug mode (`dcsr.ebreakm`) |
| Load / store misaligned | 4 / 6 | Không xảy ra với truy cập thường, vì LSU tự tách truy cập misaligned |
| Load / store access fault | 5 / 7 | Exception |
| ECALL U / M | 8 / 11 | Exception |
| CHERI fault | 28 | Exception, thông tin chi tiết trong `mtval` |
| Integrity error trên response bus | — | `alert_major_bus_o` |
| Lỗi register file ECC, lockstep mismatch, shadow CSR, PC mismatch, CHERIoT fatal, MuBi không hợp lệ | — | `alert_major_internal_o` |
| ICache ECC (sửa được bằng refetch) | — | `alert_minor_o` |
| Double fault (exception trong trap handler) | — | `double_fault_seen_o`, `cpuctrlsts.double_fault_seen` |

# 9. Hiệu năng, công suất, diện tích (PPA)

| Thông số | Giá trị |
|---|---|
| CPI (Cycles Per Instruction) của lệnh ALU | 1 |
| Load/store (không có WB stage) | 2 chu kỳ khi bus không có wait state |
| Branch taken | 3 chu kỳ (2 nếu `BranchTargetALU = 1`) |
| MUL (Fast/SingleCycle/Slow) | 3–4 / 1 / 33 chu kỳ |
| DIV (Fast/Slow) | 37 chu kỳ |
| Fmax, diện tích, công suất | `TBD`, phụ thuộc vào thư viện cell và cấu hình. Xem `syn/` |

Số chu kỳ ở trên lấy theo tài liệu tham chiếu Ibex (`doc/03_reference/pipeline_details.rst`) và cần được xác nhận lại trên cấu hình CHERIoT.

# 10. Bảo mật, an toàn và độ tin cậy

| Cơ chế | Parameter | Mục tiêu |
|---|---|---|
| Dual-core lockstep | `SecureIbex` | Phát hiện fault injection và glitch (SEC_CM: LOGIC.SHADOW) |
| Dummy instruction | `SecureIbex` | Chống side-channel về timing và power |
| ECC register file (lockstep) | `SecureIbex` | Phát hiện lỗi bit trong register file |
| MuBi cho tín hiệu điều khiển | `SecureIbex` | Chống glitch trên tín hiệu enable |
| Bus integrity (SECDED) | `MemECC` | Phát hiện lỗi trên interconnect |
| ICache scrambling (PRINCE) | `ICacheScramble` | Bảo mật nội dung cache |
| PMP / ePMP | `PMPEnable` | Cách ly bộ nhớ |
| CHERIoT capability + TRVK | `BaseIsa` | Memory safety: bounds, permission, sealing, revocation |

# 11. DFT và tích hợp vật lý

- `test_en_i` mở mọi clock gate. `scan_rst_ni` bypass reset nội bộ (dùng trong lockstep reset).
- Register file latch-based (`RegFileLatch`) cần lưu ý khi chèn scan.
- Macro RAM của ICache được cấu hình qua `ram_cfg_*`.
- SDC (Synopsys Design Constraints), floorplan: `TBD`. Có thể tham khảo `syn/` và `lint/`.

# 12. Verification

- Môi trường UVM (Universal Verification Methodology) và co-simulation với Spike nằm trong `dv/`. Formal verification nằm trong `formal/`.
- RVFI cung cấp trace của các lệnh đã retire, dùng cho formal và co-simulation.
- Test plan: `doc/03_reference/testplan.rst`, coverage plan: `coverage_plan.rst`.

# 13. Giả định và quyết định còn mở

| ID | Nội dung | Trạng thái |
|---|---|---|
| A-01 | Số chu kỳ thực tế trên cấu hình CHERIoT | `TBD` |
| A-02 | Fmax và diện tích cho từng cấu hình | `TBD` |
| A-03 | Định nghĩa đầy đủ các bit của `cpuctrlsts` và `cdbg_ctrl` | Xem `ibex_cs_registers.sv` |

# 14. Chữ viết tắt

| Viết tắt | Nghĩa |
|---|---|
| CHERIoT | Capability Hardware Enhanced RISC Instructions for IoT |
| CSR | Control and Status Register |
| ECC | Error Correcting Code |
| HAS | Hardware Architecture Specification |
| MAS | Micro-Architecture Specification |
| MuBi | Multi-Bit encoded boolean |
| NMI | Non-Maskable Interrupt |
| OBI | Open Bus Interface |
| PCC | Program Counter Capability |
| PMP | Physical Memory Protection |
| RVFI | RISC-V Formal Interface |
| SCR | Special Capability Register |
| SECDED | Single Error Correction, Double Error Detection |
| TRVK | Temporal Revocation (khối kiểm tra thu hồi capability) |
| WFI | Wait For Interrupt |
