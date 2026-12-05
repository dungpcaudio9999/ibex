---
title: "Ibex (CHERIoT) – Micro-Architecture Specification (MAS)"
subtitle: "Đặc tả vi kiến trúc cho các module trong ibex_top"
date: "05/12/2026"
lang: vi-VN
---

# Quản lý tài liệu

| Trường | Giá trị |
|---|---|
| Top module | `ibex_top` |
| Loại tài liệu | MAS (Micro-Architecture Specification) |
| Baseline RTL | Commit `8b8ee08`, thư mục `rtl/` |
| Tài liệu cấp trên | `Ibex_HAS.docx` |
| Trạng thái | Draft. Trích xuất ngược từ RTL |

**Cách đọc.** Mỗi module có các phần: chức năng, cấu trúc nội bộ, FSM (Finite State Machine) nếu có, hành vi theo chu kỳ và bảng port. Bảng port được sinh tự động từ RTL bằng `tools/extract_ports.py`, nên luôn khớp với source tại baseline. Tên signal được giữ nguyên như trong RTL.

# 1. Phân cấp RTL (RTL hierarchy)

| Cấp | Instance | Module | File | Điều kiện generate |
|---|---|---|---|---|
| 0 | — | `ibex_top` | `ibex_top.sv` | |
| 1 | `core_clock_gate_i` | `prim_clock_gating` | vendor | |
| 1 | `u_ibex_core` | `ibex_core` | `ibex_core.sv` | |
| 2 | `if_stage_i` | `ibex_if_stage` | `ibex_if_stage.sv` | |
| 3 | `icache_i` / `prefetch_buffer_i` | `ibex_icache` / `ibex_prefetch_buffer` | | `ICache` |
| 4 | `fifo_i` | `ibex_fetch_fifo` | | |
| 3 | `compressed_decoder_i` | `ibex_compressed_decoder` | | |
| 3 | `dummy_instr_i` | `ibex_dummy_instr` | | `DummyInstructions` |
| 3 | `branch_predict_i` | `ibex_branch_predict` | | `BranchPredictor` |
| 2 | `id_stage_i` | `ibex_id_stage` | `ibex_id_stage.sv` | |
| 3 | `decoder_i` | `ibex_decoder` | | |
| 3 | `controller_i` | `ibex_controller` | | |
| 2 | `ex_block_i` | `ibex_ex_block` | `ibex_ex_block.sv` | |
| 3 | `alu_i` | `ibex_alu` | | |
| 3 | `gen_multdiv_slow/fast.multdiv_i` | `ibex_multdiv_fast` / `ibex_multdiv_slow` | | `RV32M` |
| 2 | `u_ibex_cheriot_ex` | `ibex_cheriot_ex` | `ibex_cheriot_ex.sv` | `BaseIsaRV32IorCHERIoT` |
| 2 | `load_store_unit_i` | `ibex_load_store_unit` | | |
| 2 | `wb_stage_i` | `ibex_wb_stage` | | |
| 2 | `cs_registers_i` | `ibex_cs_registers` | | |
| 3 | `u_*_csr` | `ibex_csr` | | |
| 3 | `mcycle_counter_i`, … | `ibex_counter` | | |
| 2 | `pmp_i` | `ibex_pmp` | | `PMPEnable` |
| 1 | `gen_regfile_*.register_file_i` | `ibex_register_file_ff/fpga/latch` | | `RegFile` |
| 1 | `gen_rams.*` | `prim_ram_1p` / `prim_ram_1p_scr` | vendor | `ICache` |
| 1 | `gen_lockstep.u_ibex_lockstep` | `ibex_lockstep` | `ibex_lockstep.sv` | `SecureIbex` |
| 1 | `gen_cheriot_trvk.i_ibex_trvk` | `ibex_trvk` | `ibex_trvk.sv` | `BaseIsaRV32IorCHERIoT` |
| — | package | `ibex_pkg`, `ibex_cheriot_pkg` | | |

# 2. Pipeline của `ibex_core`

![Pipeline của ibex_core](../diagrams/core_pipeline.png){width=100%}

## 2.1 Tổ chức pipeline

| Stage | Thanh ghi pipeline | Nội dung |
|---|---|---|
| IF | Output của prefetch buffer / ICache, `instr_rdata_id_o`, `pc_id_o` | Fetch, giải nén, dummy instruction |
| ID/EX | ID stage và EX block chạy cùng một chu kỳ | Decode, đọc RF, tính toán, phát request LSU |
| WB (tùy chọn) | `wb_stage_i` khi `WritebackStage = 1` | Ghi RF, chờ response của load/store |

- Khi `WritebackStage = 0`: pipeline có 2 stage. Load/store giữ lệnh ở ID cho tới khi có response.
- Khi `WritebackStage = 1`: pipeline có 3 stage. Load/store chuyển sang WB ngay sau khi được grant, ID có thể nhận lệnh tiếp theo. Kết quả từ WB được forward về ID.

## 2.2 Hazard và stall

| Nguyên nhân | Cơ chế |
|---|---|
| Lệnh nhiều chu kỳ (MUL/DIV, branch, jump, load/store) | `id_fsm_q`: `FIRST_CYCLE` → `MULTI_CYCLE` |
| Phụ thuộc vào kết quả load đang ở WB | `stall_ld_hz`, giữ ID 1 chu kỳ |
| WB stage chưa sẵn sàng | `stall_wb` |
| Lệnh đặc biệt (CSR side-effect, FENCE.I, MRET, WFI) | Controller vào `FLUSH` |
| CHERIoT capability load/store (2 word) | LSU dùng `CTX_*` state, ID bị stall |

## 2.3 Forwarding

Forwarding chỉ có khi `WritebackStage = 1`. Operand A/B được lấy từ `rf_wdata_fwd_wb` nếu `rf_waddr_wb == rs1/rs2` và lệnh ở WB đang ghi hợp lệ. Với CHERIoT, capability đi kèm cũng được forward.

# 3. IF stage (`ibex_if_stage`)

## 3.1 Chức năng

- Chọn PC tiếp theo qua `pc_mux_i`: `PC_BOOT`, `PC_JUMP`, `PC_EXC`, `PC_ERET`, `PC_DRET`, `PC_BP`.
- `PC_BOOT` = `{boot_addr_i[31:8], 8'h80}`. `PC_EXC` chọn giữa `mtvec` (exception), `mtvec + 4*cause` (vectored interrupt), `DmHaltAddr` và `DmExceptionAddr` (debug).
- Phát hiện lệnh nén (`instr_is_compressed`) và mở rộng lệnh nén thành lệnh 32 bit.
- Zcmp (push/pop): compressed decoder sinh chuỗi micro-op, trạng thái theo `instr_exp_e` (`INSTR_NOT_EXPANDED`, `INSTR_EXPANDED`, `INSTR_EXPANDED_COMMIT`).
- Báo lỗi fetch: `instr_fetch_err` (bus error), PMP error, và lỗi integrity khi `MemECC = 1`.

## 3.2 Prefetch buffer (`ibex_prefetch_buffer`)

- Có tối đa `NUM_REQS = 2` request đang chờ trên instruction bus.
- `ibex_fetch_fifo` lưu dữ liệu đã fetch, aligned theo halfword để xử lý lệnh 32 bit nằm vắt qua ranh giới word.
- Khi có branch, request cũ bị discard (`discard_req`), response tương ứng bị bỏ qua.

## 3.3 ICache (`ibex_icache`)

| Thông số | Giá trị (`ibex_pkg`) |
|---|---|
| Dung lượng | `IC_SIZE_BYTES` = 4096 |
| Số way | `IC_NUM_WAYS` = 2 |
| Kích thước line | `IC_LINE_SIZE` = 64 bit (8 byte) |
| Số line mỗi way | 4096 / 2 / 8 = 256 → `IC_INDEX_W` = 8 |
| Tag | `IC_TAG_SIZE` = 32 − 8 − 3 + 1 (valid) = 22 bit |
| ECC | Data +7 bit, tag +6 bit (`ICacheECC`) |

Pipeline 2 stage (IC0: lookup tag/data RAM, IC1: so sánh tag, chọn way). Có fill buffer để refill line. Thay thế way theo cơ chế round-robin hoặc chọn way còn trống. Lỗi ECC dẫn tới invalidate line, refetch và `alert_minor_o`.

**FSM invalidation:**

![FSM invalidation của ICache](../diagrams/icache_inval_fsm.png){width=85%}

| State | Mô tả |
|---|---|
| `OUT_OF_RESET` | Trạng thái sau reset |
| `AWAIT_SCRAMBLE_KEY` | Chờ `scramble_key_valid` khi dùng scrambling |
| `INVAL_CACHE` | Ghi invalid lần lượt cho mọi index |
| `INVAL_IDLE` | Cache hoạt động. Nhận `icache_inval_i` (FENCE.I) để invalidate lại |

## 3.4 Timing của ICache

![Timing ICache: hit, rồi miss và refill](../diagrams/icache_wave.png){width=100%}

Waveform minh họa trường hợp `icache_enable = 1`, bus không có wait state. Line dài 8 byte, nên A và A+8 thuộc hai line khác nhau (L0 và L1).

| Chu kỳ | Diễn biến |
|---|---|
| C0 | `branch_i = 1`. Lookup địa chỉ A ở IC0. Vì có branch, cache phát request speculative ra bus ngay (`fill_spec_req`) |
| C1 | IC1: hit L0. Request speculative bị hủy vì chưa được grant. `valid_o = 1`, `rdata_o` lấy từ data RAM. IC0 lookup line kế tiếp (A+8) |
| C2 | IC1: miss L1. Fill buffer phát `instr_req_o` cho A+8 (`fill_ext_req`). Word thứ hai của L0 (A+4) được cấp từ fill buffer |
| C3 | Request beat 2 (A+C) được grant. Response của A+8 về và được chuyển thẳng ra `rdata_o` |
| C4 | Response của A+C về và được chuyển ra IF |
| C5 | Fill buffer đã đủ line, ghi vào tag RAM và data RAM (`fill_ram_req`) |

Quy tắc chính (theo `rtl/ibex_icache.sv` và `doc/03_reference/icache.rst`):

- Mọi lookup đều được cấp một fill buffer ở IC0.
- Request ra bus bắt đầu từ word cần dùng và kéo dài tới cuối line (`fill_ext_beat` = offset + bộ đếm).
- Lỗi ECC ở IC1 hủy hit, dẫn tới refetch từ bus.
- Request speculative chỉ được phát khi có branch hoặc khi cache bị tắt.

Số chu kỳ chờ thực tế phụ thuộc vào latency của memory.

## 3.5 Dummy instruction (`ibex_dummy_instr`)

Khi `SecureIbex = 1`, khối này chèn lệnh ALU giả (ADD/MUL/DIV/AND) ở các thời điểm ngẫu nhiên, dựa trên LFSR với seed `RndCnstLfsrSeed`. Lệnh giả ghi vào thanh ghi x0 ẩn (bị suppress) nên không ảnh hưởng trạng thái kiến trúc. Tần suất được điều khiển qua `cpuctrlsts.dummy_instr_mask`.

## 3.6 Bảng port

{{PORTS:ibex_if_stage.sv:ibex_if_stage}}

# 4. ID stage (`ibex_id_stage`)

## 4.1 Chức năng

- Instance `ibex_decoder` và `ibex_controller`.
- Chọn operand: `op_a_mux_sel` (`OP_A_REG_A`, `OP_A_FWD`, `OP_A_CURRPC`, `OP_A_IMM`) và `op_b_mux_sel` (`OP_B_REG_B`, `OP_B_IMM`). Immediate được chọn theo `imm_b_mux_sel`: I, S, B, U, J, INCR_PC.
- Tạo tín hiệu enable cho ALU, MultDiv, LSU, CSR và CHERIoT EX.
- FSM `id_fsm_q`: `FIRST_CYCLE` / `MULTI_CYCLE`, dùng cho lệnh nhiều chu kỳ.
- Quyết định branch (`branch_set`), jump (`jump_set`) và đẩy PC mới về IF.

## 4.2 Decoder (`ibex_decoder`)

Decoder giải mã các opcode: `LOAD 0x03`, `MISC_MEM 0x0F`, `OP_IMM 0x13`, `AUIPC 0x17`, `STORE 0x23`, `OP 0x33`, `LUI 0x37`, `BRANCH 0x63`, `JALR 0x67`, `JAL 0x6F`, `SYSTEM 0x73`. Với CHERIoT có thêm `OPCODE_CHERI 0x5B` và `OPCODE_AUICGP 0x7B`.

Decoder báo `illegal_insn` cho: opcode không hợp lệ, extension bị tắt bằng parameter, register index ≥ 16 khi RV32E hoặc khi CHERIoT bật, và CSR không tồn tại hoặc không đủ quyền.

## 4.3 Controller (`ibex_controller`)

![FSM của controller](../diagrams/controller_fsm.png){width=100%}

| State | Hành động chính | Điều kiện chuyển |
|---|---|---|
| `RESET` | Giữ fetch disabled | → `BOOT_SET` |
| `BOOT_SET` | `pc_mux = PC_BOOT`, `pc_set = 1` | → `FIRST_FETCH` |
| `FIRST_FETCH` | Chờ lệnh đầu tiên | `id_in_ready` → `DECODE`. `handle_irq` → `IRQ_TAKEN`. `enter_debug_mode` → `DBG_TAKEN_IF` |
| `DECODE` | Hoạt động bình thường, xử lý branch/jump | `special_req` → `FLUSH`. IRQ hoặc debug (khi không stall) → `IRQ_TAKEN` / `DBG_TAKEN_IF` |
| `FLUSH` | Flush pipeline, xử lý exception/MRET/DRET/WFI/FENCE.I, cập nhật `mepc/mcause/mtval` | → `DECODE`, `WAIT_SLEEP` (WFI) hoặc `DBG_TAKEN_ID` (ebreak vào debug) |
| `IRQ_TAKEN` | Chọn interrupt theo ưu tiên: NMI > fast > external > software > timer. `pc_mux = PC_EXC` | → `DECODE` |
| `DBG_TAKEN_IF` | Vào debug mode do `debug_req` hoặc single step. Lưu `dpc` = PC của lệnh kế tiếp | → `DECODE` |
| `DBG_TAKEN_ID` | Vào debug mode do EBREAK hoặc trigger. Lưu `dpc` = PC của lệnh hiện tại | → `DECODE` |
| `WAIT_SLEEP` | Chờ 1 chu kỳ trước khi ngủ | → `SLEEP` |
| `SLEEP` | `ctrl_busy_o = 0` để clock bị gate | IRQ/NMI/debug → `FIRST_FETCH` |

**Xử lý lỗi CHERIoT trong `FLUSH`.** Khi `cheriot_enable_i == IbexMuBiOn` và lỗi đến từ LSU hoặc CHERIoT EX (`lsu_err_is_cheriot_q`), `mcause` = 28 (CHERI fault). `mtval` lấy từ `cheriot_wb_err_info_i`, gồm mã lỗi và chỉ số thanh ghi. Bit 11 và 12 của `cheriot_wb_err_info_i` phân biệt lỗi PCC và lỗi địa chỉ SCR không hợp lệ.

**NMI.** NMI có hai nguồn: `irq_nm_ext_i` và `irq_nm_int` (do lỗi ECC của load response, `NMI_INT_CAUSE_ECC`). `nmi_mode_q` ngăn NMI lồng nhau. Core thoát NMI mode bằng MRET.

## 4.4 Bảng port

{{PORTS:ibex_id_stage.sv:ibex_id_stage}}

# 5. EX block (`ibex_ex_block`)

## 5.1 ALU (`ibex_alu`)

- Adder 33 bit dùng chung cho ADD/SUB/so sánh. Kết quả adder (`alu_adder_result_ex_o`) cũng được dùng làm địa chỉ cho LSU.
- Shifter dùng chung cho SLL/SRL/SRA. RV32B thêm ROR/ROL, GREV/GORC, SHFL.
- Các nhóm toán tử theo `alu_op_e`: arithmetic, logic, shift, compare, min/max, pack, sign-extend, count (CLZ/CTZ/CPOP), bit set/clear (Zbs), carry-less multiply (Zbc), CRC32. Số toán tử có sẵn phụ thuộc vào `RV32B`.
- `BranchTargetALU = 1`: có adder riêng tính địa chỉ branch, để ALU chính tính điều kiện branch song song. Branch taken giảm còn 2 chu kỳ.

## 5.2 MultDiv

| Biến thể | Module | MUL | DIV |
|---|---|---|---|
| `RV32MSlow` | `ibex_multdiv_slow` | Shift-add 1 bit/chu kỳ (~33 chu kỳ) | 37 chu kỳ |
| `RV32MFast` | `ibex_multdiv_fast` | 3 bộ nhân 17×17, FSM `ALBL/ALBH/AHBL/AHBH` (3–4 chu kỳ) | 37 chu kỳ |
| `RV32MSingleCycle` | `ibex_multdiv_fast` | 3 bộ nhân 16×16 song song, FSM `MULL/MULH` (1–2 chu kỳ) | 37 chu kỳ |

![FSM của MultDiv](../diagrams/multdiv_fsm.png){width=100%}

Bộ chia dùng thuật toán long division, 1 bit mỗi chu kỳ. Các trường hợp đặc biệt (chia cho 0, overflow) được xử lý theo RISC-V spec. Kết quả trung gian (`imd_val`) được lưu trong ID stage để giảm số thanh ghi trong EX.

## 5.3 Bảng port của `ibex_alu`

{{PORTS:ibex_alu.sv:ibex_alu}}

# 6. CHERIoT EX (`ibex_cheriot_ex`)

## 6.1 Định dạng capability

| Trường | Độ rộng | Mô tả |
|---|---|---|
| Address | 32 | Địa chỉ (con trỏ) |
| Tag | 1 | Valid bit, lưu ngoài bộ nhớ dữ liệu (`data_tag_*`) |
| Permissions | 6 (nén) / 12 (giải nén) | U0, SE, US, EX, SR, MC, LD, SL, LM, SD, GL, ... |
| Otype | 3 | Object type (sealing) |
| Exponent | 4 (nén) / 5 | |
| Base / Top | 9 + 9 | Bounds nén |
| Correction | 2 | Bit [34:33], chỉ có trong register file |

`cap_t` có `REGCAP_W = 35` bit. 33 bit thấp khớp 1:1 với định dạng trong bộ nhớ. Một capability trong bộ nhớ chiếm 64 bit, gồm word thấp (address) và word cao (metadata).

## 6.2 Chức năng

- Thực thi lệnh CHERIoT: `CGetPerm/Type/Base/Len/Tag/Addr/High/Top`, `CSetAddr`, `CIncAddr[Imm]`, `CSetBounds[Exact/Imm/RoundDown]`, `CRRL`, `CRAM`, `CAndPerm`, `CSeal/CUnseal`, `CMove`, `CClearTag`, `CTestSubset`, `CSetEqualExact`, `CSub`, `CSpecialRW`, `AUIPCC`, `AUICGP`, `CJAL/CJALR`.
- Chọn adder theo `cheriot_adder_a_sel_e` (ZERO/IMM12/IMM21/IMM20/RS2) và `cheriot_adder_b_sel_e` (ZERO/RS1/PC).
- Kiểm tra bounds và permission cho mọi load/store khi CHERIoT bật. Lỗi được báo qua `lsu_cheriot_err_o`. Truy cập misaligned chỉ kiểm tra địa chỉ đầu.
- Quản lý PCC (Program Counter Capability): cập nhật khi jump hoặc MRET (`branch_req_o`), kiểm tra quyền execute.
- Legalization khi ghi SCR: `MTCC` (căn chỉnh, quyền EX), `MEPCC`. Nếu không hợp lệ thì tag bị xóa.
- `store_local` (store capability local vào vùng không có quyền SL) chỉ xóa tag, trừ khi debug control yêu cầu báo fault.
- Stack high-water mark: cập nhật `mshwm` khi store vào vùng `[mshwmb, mshwm)`.

## 6.3 Bảng port

{{PORTS:ibex_cheriot_ex.sv:ibex_cheriot_ex}}

# 7. Load-Store Unit (`ibex_load_store_unit`)

## 7.1 Chức năng

- Địa chỉ được lấy từ adder của ALU (`adder_result_ex_i`). Byte enable được tạo theo kiểu truy cập (byte/half/word) và offset.
- Truy cập misaligned được tách thành 2 transaction (`split_misaligned_access`). Dữ liệu của lần đọc đầu được lưu trong `rdata_q`.
- Load được sign/zero-extend.
- Truy cập capability gồm 2 word (`CTX_*` state). FSM nhận `cap_rx_fsm_t` (`CRX_IDLE`, `CRX_WAIT_RESP1`, `CRX_WAIT_RESP2`) để ghép 2 word và tag thành capability.
- Báo lỗi: `load_err_o`, `store_err_o` (bus error, PMP error), `lsu_cheriot_err` và integrity error (`load_resp_intg_err_o`, `store_resp_intg_err_o`).

## 7.2 FSM

![FSM của LSU](../diagrams/lsu_fsm.png){width=100%}

| State | Ý nghĩa |
|---|---|
| `IDLE` | Không có transaction, hoặc transaction đơn đã được grant ngay |
| `WAIT_GNT_MIS` | Chờ grant cho phần thứ nhất của truy cập misaligned |
| `WAIT_RVALID_MIS` | Chờ response phần 1 và grant phần 2 |
| `WAIT_RVALID_MIS_GNTS_DONE` | Phần 2 đã được grant, chờ response phần 1 |
| `WAIT_GNT` | Chờ grant (truy cập aligned, hoặc phần 2 của misaligned) |
| `CTX_WAIT_GNT1` | Capability: chờ grant word 0 |
| `CTX_WAIT_GNT2` | Capability: chờ grant word 1 |
| `CTX_WAIT_RESP` | Capability: chờ response cuối |

## 7.3 Timing của LSU

Các waveform dưới đây minh họa trường hợp `WritebackStage = 0`. `data_req_o` được tạo combinational ngay trong chu kỳ lệnh ở ID (state `IDLE`). Response luôn đến theo đúng thứ tự request.

**a) Load aligned, có 1 wait state ở grant**

![Timing LSU: load aligned](../diagrams/lsu_wave_aligned.png){width=90%}

- C0: request chưa được grant, FSM chuyển sang `WAIT_GNT`.
- C1: có grant, FSM quay về `IDLE`.
- C2: `data_rvalid_i` báo dữ liệu đã về. Dữ liệu được ghi vào RF, và ID nhận lệnh mới.
- Khi bus không có wait state, một lệnh load chiếm 2 chu kỳ.

**b) Load misaligned (LW tại 0x1002)**

![Timing LSU: load misaligned](../diagrams/lsu_wave_misaligned.png){width=90%}

- Truy cập được tách thành 2 transaction. Phần 1: `0x1000`, `be = 1100`. Phần 2: `0x1004`, `be = 0011`.
- Phần 2 được phát trong `WAIT_RVALID_MIS`, trước khi phần 1 có response. `addr_incr_req_o` yêu cầu ID/EX cộng địa chỉ thêm 4.
- Phần 2 được grant khi chưa có `rvalid` của phần 1, nên FSM chuyển sang `WAIT_RVALID_MIS_GNTS_DONE`.
- Dữ liệu phần 1 được giữ trong `rdata_q`. Kết quả cuối được ghép từ `rdata_q` và D1.
- Nếu có lỗi bus hoặc PMP ở bất kỳ phần nào, cả lệnh báo exception. `mtval` chứa địa chỉ của phần bị lỗi.

**c) Load capability (CHERIoT, CLC tại 0x2000)**

![Timing LSU: capability load](../diagrams/lsu_wave_cap.png){width=90%}

- Điều kiện: `cheriot_enable_i = IbexMuBiOn`, `lsu_is_cap_i = 1`.
- Hai word được phát liên tiếp. Đường đi của FSM: `IDLE` → `CTX_WAIT_GNT2` → `CTX_WAIT_RESP`.
- Word thấp (address) được lưu ở `cap_lsw_data_q` và `cap_lsw_tag_q`. Khi word cao (metadata) về, capability được ghép lại và ghi vào RF.
- Nếu `ibex_cheriot_ex` báo lỗi bounds hoặc permission (`cpu_req_erred`), `data_req_o` không được assert. LSU trả error ngay trong `IDLE`.
- Khi có TRVK trên đường data, response của word metadata có thể bị trễ thêm do tra cứu revocation bitmap. Tag trả về có thể bị xóa.

Lưu ý: waveform minh họa trình tự của state và handshake theo RTL. Thời điểm chính xác của `rvalid` phụ thuộc vào slave.

## 7.4 Bảng port

{{PORTS:ibex_load_store_unit.sv:ibex_load_store_unit}}

# 8. WB stage (`ibex_wb_stage`)

- `WritebackStage = 0`: bypass. Dữ liệu ghi RF lấy trực tiếp từ ID/EX hoặc từ LSU response.
- `WritebackStage = 1`: lưu `rf_waddr`, `rf_wdata`, PC và loại lệnh (`wb_instr_type_e`: `WB_INSTR_LOAD`, `WB_INSTR_STORE`, `WB_INSTR_OTHER`). Đếm `instret` khi lệnh hoàn tất. Load ghi RF khi `lsu_resp_valid`.
- Mux chọn nguồn ghi: `rf_wdata_id` hoặc `rf_wdata_lsu` (kèm capability khi CHERIoT bật).
- Báo `outstanding_load_wb_o` và `outstanding_store_wb_o` cho controller.

{{PORTS:ibex_wb_stage.sv:ibex_wb_stage}}

# 9. CSR (`ibex_cs_registers`)

## 9.1 Cấu trúc

- Mỗi CSR có trạng thái được hiện thực bằng một instance `ibex_csr`. Khi `ShadowCopy = 1` (SecureIbex), mỗi CSR có thêm bản sao đảo bit. Sai lệch giữa hai bản gây `csr_shadow_err` và `alert_major_internal_o`.
- Thao tác: `CSR_OP_READ`, `CSR_OP_WRITE`, `CSR_OP_SET`, `CSR_OP_CLEAR`. Truy cập CSR không tồn tại hoặc không đủ quyền gây `illegal_csr_insn_o`.
- Counter: `mcycle`, `minstret` (64 bit) và `mhpmcounter3..(3+MHPMCounterNum−1)` (`MHPMCounterWidth` bit), dùng `ibex_counter`. Các event gồm: load, store, jump, branch, branch taken, compressed, MUL wait, DIV wait, load hazard, fetch wait.
- PMP CSR: `pmpcfg`, `pmpaddr`, `mseccfg`, có lock bit và logic theo ePMP.
- Debug CSR: `dcsr`, `dpc`, `dscratch0/1`. Trigger: `tselect`, `tdata1/2/3`.
- NMI/exception stack: `mstack`, `mstack_epc`, `mstack_cause` lưu trạng thái khi NMI xảy ra trong trap handler.
- CHERIoT: `mshwm`, `mshwmb`, `cdbg_ctrl`. Các SCR (`MTCC`, `MTDC`, `MSCRATCHC`, `MEPCC`) giữ capability đầy đủ.
- `cpuctrlsts` (0x7C0): `icache_enable`, `data_ind_timing`, `dummy_instr_en`, `dummy_instr_mask`, `sync_exc_seen`, `double_fault_seen`, `ic_scr_key_valid`. `secureseed` (0x7C1): seed cho LFSR của dummy instruction.

## 9.2 Bảng port

{{PORTS:ibex_cs_registers.sv:ibex_cs_registers}}

# 10. PMP (`ibex_pmp`)

- `PMPNumChan = 3` channel: `PMP_I` (fetch), `PMP_I2` (nửa sau của lệnh 32 bit vắt qua ranh giới word) và `PMP_D` (data).
- Các mode: OFF, TOR (Top Of Range), NA4, NAPOT. Granularity được tính theo `PMPGranularity`.
- Region có số thứ tự nhỏ nhất khớp địa chỉ sẽ quyết định quyền. ePMP: MML (Machine Mode Lockdown), MMWP (Machine Mode Whitelist Policy), RLB (Rule Locking Bypass).
- Debug mode: truy cập vùng DM (`DmBaseAddr`/`DmAddrMask`) luôn được phép.

{{PORTS:ibex_pmp.sv:ibex_pmp}}

# 11. Register file

| Biến thể | Hiện thực | Ghi chú |
|---|---|---|
| `RegFileFF` | Flip-flop | Mặc định. Phù hợp ASIC/FPGA, dễ verify |
| `RegFileFPGA` | Distributed RAM | Ghi đồng bộ, tối ưu cho FPGA |
| `RegFileLatch` | Latch + clock gating | Diện tích nhỏ nhất cho ASIC, cần lưu ý STA/DFT |

- 2 port đọc (A, B), 1 port ghi (A). Thanh ghi x0 luôn đọc ra `WordZeroVal`.
- 32 thanh ghi (16 thanh ghi khi `RV32E`).
- CHERIoT: dùng chung storage. Khi `cheriot_enable_i == IbexMuBiOn`, mỗi entry lưu capability `CapWidth` bit (`wcap_a_i`). Ngược lại, chỉ phần dữ liệu 32 bit được dùng.
- Khi `RegFileLockstepECC = 1`, dữ liệu có thêm 7 bit ECC. Lỗi được báo qua `err_o` và gây `alert_major_internal_o`.
- `dummy_instr_id_i`/`dummy_instr_wb_i`: lệnh dummy ghi vào thanh ghi x0 ẩn.

{{PORTS:ibex_register_file_ff.sv:ibex_register_file_ff}}

# 12. Lockstep (`ibex_lockstep`)

- Khối này instance một shadow `ibex_core` thứ hai. Input của shadow core được trễ `LockstepOffset` chu kỳ qua shift register.
- Output của core chính được trễ tương ứng rồi so sánh với output của shadow core. Các output được so sánh gồm: bus request, register file write, CSR, alert, `core_busy`.
- Trình tự reset: shadow core được reset ngay khi `rst_ni` assert. Một counter đếm tới `LockstepOffset`, sau đó shadow core được nhả reset đồng bộ. Phép so sánh được bật ở chu kỳ tiếp theo (`lockstep_cmp_en_o = IbexMuBiOn`).
- Mismatch gây `alert_major_internal_o`. Lỗi ECC trên register file của shadow core cũng được kiểm tra.
- Output của shadow core (`*_shadow_o`) được đưa ra ngoài để SoC có thể so sánh thêm ở cấp interconnect.

# 13. TRVK (`ibex_trvk`)

## 13.1 Chức năng

TRVK nằm giữa data port của core (upstream) và data bus (downstream). Khi load một capability có tag hợp lệ, TRVK tính địa chỉ revocation bit tương ứng với base của capability, đọc bitmap qua port `revbm_*`, và xóa tag trả về upstream nếu bit revoked được set.

## 13.2 Cấu trúc

| Phần | Mô tả |
|---|---|
| Upstream → Downstream intercept | Payload OBI được forward nguyên vẹn. Handshake chỉ tiến khi cả downstream và alignment store đều sẵn sàng |
| Alignment store (64 bit) | Ghi nhận request nào là word thấp hay word cao của capability đã aligned |
| Pointer store | Lưu word thấp (con trỏ) của capability để tính base khi word cao đến |
| Base calculation | Giải nén bounds từ metadata và địa chỉ để tính base của capability |
| Bitmap addressing | `revbm_bit_addr = (cap_base − heap_base_addr_i) >> 3`: mỗi bit ứng với 8 byte (một capability 64 bit). Word address = `revbm_bit_addr >> 5`, cộng với `RevBitmapBaseAddr`. Bit select = `revbm_bit_addr[4:0]`. Nếu base nằm ngoài vùng bitmap (`revbm_out_of_range`) hoặc capability là sealing cap, TRVK không tra cứu bitmap |
| Response latching | Giữ response downstream trong khi chờ response của bitmap |
| ECC | Kiểm tra `revbm_rdata_intg_i` khi `MemECC = 1` |

Giả định: một tagged capability load luôn đến downstream dưới dạng đúng 2 response 32 bit liên tiếp, không bị xen ngang, từ một requester in-order. `NumOutstanding = MaxOutstandingDSideAccesses = 2`.

{{PORTS:ibex_trvk.sv:ibex_trvk}}

# 14. `ibex_top`: logic glue

- **Clock gating**: `core_busy_q` là flop của `core_busy_d` từ core. Với SecureIbex, flop này dùng `prim_flop` MuBi.
- **Buffer bảo mật**: `fetch_enable_i`, `mcounteren_writable_i`, alert và integrity bit được đi qua `prim_buf` để tránh tool synthesis tối ưu bỏ.
- **MemECC**: `prim_secded_inv_39_32_enc` tạo `data_wdata_intg_o`. Decoder kiểm tra `instr/data_rdata_intg_i` trong core.
- **ICache RAM**: mỗi way có 1 tag RAM (`TagSizeECC` bit × `IC_NUM_LINES`) và 1 data RAM (`LineSizeECC` bit). Khi `ICacheScramble = 1`, dùng `prim_ram_1p_scr` với key và nonce lấy từ `scramble_key_i/nonce_i`.
- **Assertion**: theo dõi số data access đang chờ (≤ 2), kiểm tra tính ổn định của bus khi `SecureIbex`, và kiểm tra integrity.

{{PORTS:ibex_top.sv:ibex_top}}

# 15. Mapping verification

| Khối | Phương pháp | Vị trí |
|---|---|---|
| Toàn core | UVM + co-simulation (Spike), RVFI | `dv/uvm/core_ibex` |
| ICache | UVM riêng | `dv/uvm/icache` |
| Formal | RVFI, assertion | `formal/` |
| Assertion nội bộ | `prim_assert` | Trong từng file RTL |

# 16. Phụ lục: tái tạo tài liệu

```bash
python3 doc_has_mas/tools/make_diagrams.py        # sinh .drawio + .svg
node doc_has_mas/tools/render.js doc_has_mas/diagrams   # SVG -> PNG
python3 doc_has_mas/tools/build_docs.py           # MD -> DOCX
```
