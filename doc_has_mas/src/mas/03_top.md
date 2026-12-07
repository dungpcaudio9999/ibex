# 3. `ibex_top` – logic tích hợp

## 3.1 Chức năng

`ibex_top` không chứa logic xử lý lệnh. Module này:

1. Gate clock cho core khi core không hoạt động.
2. Instance register file theo `RegFile`, RAM của ICache theo `ICache`/`ICacheScramble`.
3. Lưu key/nonce scrambling và quản lý handshake xin key mới.
4. Ghép bit integrity (`*_intg`) vào dữ liệu bus khi `MemECC = 1`.
5. Chèn `ibex_trvk` vào đường data khi có CHERIoT. Nếu không có CHERIoT, nối thẳng.
6. Instance `ibex_lockstep` và tạo bản sao (buffered) của mọi I/O của core.
7. OR các nguồn alert thành 3 output alert.

![Sơ đồ khối ibex_top](../diagrams/top_level.png){width=100%}

## 3.2 Clock gating

| Thành phần | Hiện thực |
|---|---|
| `core_busy_d` | Output `core_busy_o` của `ibex_core` (MuBi). Bằng `IbexMuBiOn` khi `ctrl_busy | if_busy | lsu_busy` |
| `core_busy_q` | Flop, reset = `IbexMuBiOff`. `SecureIbex = 1`: dùng `prim_flop` 4 bit (không bị tối ưu). `SecureIbex = 0`: `always_ff` thường, chỉ bit 0 được dùng |
| `clock_en` | `SecureIbex`: `(core_busy_q != IbexMuBiOff) | debug_req_i | irq_pending | irq_nm_i`. Không secure: `core_busy_q[0] | debug_req_i | irq_pending | irq_nm_i` |
| `core_clock_gate_i` | `prim_clock_gating(.clk_i(clk_i), .en_i(clock_en), .test_en_i(test_en_i), .clk_o(clk))` |
| `core_sleep_o` | `~clock_en` |

`irq_pending` là output của core (`irq_pending_o` từ CSR = `|(mip & mie)`, không phụ thuộc `mstatus.MIE`). Vì vậy core được đánh thức bởi interrupt đã enable trong `mie` kể cả khi `mstatus.MIE = 0`, đúng với ngữ nghĩa WFI.

Do `core_busy_q` là flop, clock bị tắt một chu kỳ sau khi core báo rảnh. Controller giữ `ctrl_busy` = 1 cho tới state `SLEEP` (state `WAIT_SLEEP` tạo khoảng đệm này). Clock `clk` (đã gate) cấp cho core, register file, TRVK và lockstep. Flop `core_busy_q`, logic scrambling và RAM ICache dùng `clk_i` chưa gate.

## 3.3 Register file

| Parameter truyền xuống | Giá trị |
|---|---|
| `DataWidth` | `RegFileDataWidth = 32` |
| `WordZeroVal` | `SecdedInv3932ZeroWord` cắt về 32 bit (giá trị đọc của x0) |
| `DummyInstructions` | `SecureIbex` |
| `CapWidth` | `REGCAP_W = 35` |

Core chính được elaborate với `RegFileECC = 0`, nên `rf_wdata_wb_ecc_o = rf_wdata_wb` (32 bit) và không có kiểm tra ECC. Shadow core trong lockstep được elaborate với `RegFileECC = RegFileLockstepECC`. Khi đó shadow core tự sinh và kiểm tra 7 bit ECC cho dữ liệu (`prim_secded_inv_39_32`) và cho capability (`prim_secded_inv_64_57` trên 35 bit đệm 0 thành 57 bit). Shadow core không lưu ECC vào register file chính; nó so sánh các giá trị ECC tính lại từ dữ liệu đọc ra (xem chương Lockstep).

## 3.4 RAM của ICache

Với mỗi way `way ∈ [0, IC_NUM_WAYS)` có một tag RAM và một data RAM, single-port:

| RAM | Width | Depth | Mask | Địa chỉ |
|---|---|---|---|---|
| `tag_bank` | `TagSizeECC = 22 (+6 nếu ICacheECC)` | `IC_NUM_LINES = 256` | Ghi toàn word | `ic_tag_addr` (dùng chung mọi way) |
| `data_bank` | `LineSizeECC = 64 (+2×7 nếu ICacheECC)` | 256 | Ghi toàn word | `ic_data_addr` |

`req_i` là `ic_tag_req[way]` / `ic_data_req[way]` (one-hot hoặc broadcast khi lookup). `write_i`, `addr_i`, `wdata_i` dùng chung cho mọi way. RAM có latency đọc 1 chu kỳ (dữ liệu có ở chu kỳ sau request), khớp với pipeline IC0 → IC1 của `ibex_icache`.

Với `ICacheScramble = 1`, RAM là `prim_ram_1p_scr`: dữ liệu được mã hóa bằng PRINCE (`NumPrinceRoundsHalf = ICacheScrNumPrinceRoundsHalf`), địa chỉ được scramble với `NumAddrScrRounds = 2`. Key là `scramble_key_q`, nonce là `scramble_nonce_q`. Output `alert_o` của RAM (lỗi mã hóa MuBi nội bộ) được OR vào `alert_major_internal_o`.

## 3.5 Quản lý key scrambling (`gen_scramble`)

| Thanh ghi | Reset | Next-state |
|---|---|---|
| `scramble_key_q` [127:0] | `RndCnstIbexKey` | `scramble_key_i` khi `scramble_key_valid_i` |
| `scramble_nonce_q` [63:0] | `RndCnstIbexNonce` | `scramble_nonce_i` khi `scramble_key_valid_i` |
| `scramble_req_q` | 0 | `scramble_req_q ? ~scramble_key_valid_i : ic_scr_key_req` |
| `scramble_key_valid_q` | 1 | `scramble_req_q ? scramble_key_valid_i : (ic_scr_key_req ? 0 : scramble_key_valid_q)` |

Trình tự: khi `FENCE.I` yêu cầu invalidate ICache, `icache_i` phát `ic_scr_key_req_o`. `ibex_top` hạ `scramble_key_valid_q` và giữ `scramble_req_o = 1` cho tới khi nhận `scramble_key_valid_i`. Trong thời gian này ICache ở state `AWAIT_SCRAMBLE_KEY` và không phục vụ lookup. Khi `ICacheScramble = 0`, `scramble_req_o = 0` và `scramble_key_valid_q` hằng bằng 1.

## 3.6 Integrity của bus (`MemECC`)

- Đường đọc: `instr_rdata_core = {instr_rdata_intg_i, instr_rdata_i}` và `data_rdata_core = {trvk_rdata_intg, trvk_rdata}` (39 bit). Core giải mã ở IF stage và LSU.
- Đường ghi: LSU tạo `data_wdata_core[38:32]` bằng `prim_secded_inv_39_32_enc`. `ibex_top` đưa 7 bit này qua `prim_buf` (`u_prim_buf_data_wdata_intg`) thành `trvk_wdata_intg`.
- `MemECC = 0`: bỏ qua bit integrity, `trvk_wdata_intg = 0`.

## 3.7 Đường data và TRVK

Core nối với một bus "phía core" tên `trvk_*`. Khi `BaseIsa = BaseIsaRV32IorCHERIoT`, `i_ibex_trvk` nằm giữa `trvk_*` (upstream) và `data_*` (downstream), đồng thời điều khiển port `trvk_revbm_*`. Khi không có CHERIoT, `trvk_*` được nối thẳng vào `data_*`, `data_tag_o = 0`, `trvk_revbm_* = 0`.

Hệ quả cho lockstep: shadow core so sánh tín hiệu `trvk_*` (phía core), không phải `data_*`. TRVK nằm ngoài vùng được lockstep bảo vệ.

## 3.8 Lockstep (`gen_lockstep`)

Toàn bộ input của core và các output cần so sánh được nối vào vector `buf_in` (gồm `hart_id_i`, `boot_addr_i`, bus lệnh, bus `trvk_*`, `rf_rdata_a/b`, `rf_rcap_a/b`, `rf_wcap`, các port RAM ICache, interrupt, `debug_req_i`, `crash_dump_o`, `double_fault_seen_o`, `fetch_enable_i`, `mcounteren_writable_i`, `core_busy_d`, `cheriot_enable_i`, ...). Vector đi qua một `prim_buf` (`u_signals_prim_buf`) rồi tách lại thành các tín hiệu `*_local`. Các buffer này là rào cản tối ưu (optimization barrier): tool synthesis không được hợp nhất logic của shadow core với core chính (DC dùng `size_only`, Vivado dùng `keep`).

`ibex_lockstep` nhận các tín hiệu `*_local`, xuất `lockstep_cmp_en_o`, alert và các output `*_shadow_o`. Chi tiết ở chương Lockstep.

## 3.9 Tổng hợp alert

| Output | Nguồn |
|---|---|
| `alert_minor_o` | `core_alert_minor` (lỗi ECC ICache có thể sửa) \| `lockstep_alert_minor` |
| `alert_major_internal_o` | `core_alert_major_internal` \| `lockstep_alert_major_internal` \| `icache_tag_alert` \| `icache_data_alert` |
| `alert_major_bus_o` | `core_alert_major_bus` \| `lockstep_alert_major_bus` \| `trvk_revbm_data_intg_error` \| `trvk_revbm_device_error` |

Mọi alert của lockstep đi qua `prim_buf` trước khi OR.

## 3.10 Assertion ở top

- `MaxOutstandingDSideAccesses`: bộ đếm `pending_dside_accesses_q` theo dõi request data chưa có response. Assertion kiểm tra không vượt quá 2 và mọi `rvalid` đều ứng với một request đã grant.
- Với `SecureIbex`: các assertion `g_secure_ibex_mem_assert` kiểm tra lỗi integrity giả lập đều gây alert.
- Với `MemECC`: `u_data_intg_dec`, `u_instr_intg_dec` giải mã lại bit integrity trên bus để assertion so sánh với phát hiện của core.
- X-check: `instr_req_o`, `data_req_o` và payload phải xác định (known) khi request hợp lệ.

## 3.11 Bảng port

{{PORTS:ibex_top.sv:ibex_top}}
