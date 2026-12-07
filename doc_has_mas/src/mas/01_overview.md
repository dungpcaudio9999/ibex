# 1. Tổng quan vi kiến trúc

## 1.1 Phạm vi

MAS bao phủ toàn bộ RTL được elaborate dưới `ibex_top`:

- **Bao gồm:** `ibex_top`, `ibex_core` và mọi module con; hai package `ibex_pkg`, `ibex_cheriot_pkg`; các khối bảo mật (lockstep, dummy instruction, MuBi, ECC); khối CHERIoT (`ibex_cheriot_ex`, `ibex_trvk`).
- **Chỉ mô tả interface:** các primitive vendor `prim_*` (`prim_clock_gating`, `prim_ram_1p[_scr]`, `prim_secded_*`, `prim_lfsr`, `prim_buf`, `prim_flop`, `prim_onehot_*`, `prim_count`). Đây là thư viện chuẩn của OpenTitan, nằm ngoài phạm vi thiết kế lại.
- **Ngoài phạm vi:** `ibex_top_tracing` và `ibex_tracer`. Đây là logic chỉ dùng trong mô phỏng, chỉ được tóm tắt ở phụ lục.

## 1.2 Tóm tắt vi kiến trúc

Ibex là CPU in-order, single-issue, không có branch speculation ngoài prefetch tuần tự:

- **Pipeline 2 stage** (mặc định): IF → ID/EX. Lệnh ghi RF ở cuối chu kỳ ID/EX; load/store giữ ID cho tới khi có response.
- **Pipeline 3 stage** (`WritebackStage = 1`): IF → ID/EX → WB. Load/store rời ID ngay khi request được grant, response được xử lý ở WB. Có forwarding WB → ID.
- **Fetch** độc lập với pipeline: prefetch buffer (hoặc ICache) duy trì tối đa 2 request đang chờ, cung cấp lệnh 16/32 bit aligned theo halfword.
- **Decode và execute trong cùng một chu kỳ:** ID stage chứa decoder, controller, operand mux; EX block (ALU, multdiv) và `ibex_cheriot_ex` là logic tổ hợp cấp cho ID. Các lệnh nhiều chu kỳ (MUL/DIV, branch, jump, load/store, CHERIoT CLC/CSC) giữ ID bằng `id_fsm_q`.
- **Dual ISA:** với `BaseIsa = BaseIsaRV32IorCHERIoT`, input `cheriot_enable_i` (MuBi) chọn chế độ khi chạy. Ở chế độ CHERIoT, mỗi thanh ghi mang thêm capability 35 bit, PCC thay cho PC, kiểm tra bounds/permission thay cho PMP.

![Sơ đồ chi tiết ibex_core: stage, thanh ghi pipeline và tín hiệu liên stage](../diagrams/core_detail.png){width=100%}

## 1.3 Phân cấp RTL

| Cấp | Đường dẫn instance | Module | Generate |
|---|---|---|---|
| 0 | — | `ibex_top` | |
| 1 | `core_clock_gate_i` | `prim_clock_gating` | |
| 1 | `u_ibex_core` | `ibex_core` | |
| 2 | `u_ibex_core.if_stage_i` | `ibex_if_stage` | |
| 3 | `if_stage_i.gen_icache.icache_i` | `ibex_icache` | `ICache = 1` |
| 3 | `if_stage_i.gen_prefetch_buffer.prefetch_buffer_i` | `ibex_prefetch_buffer` | `ICache = 0` |
| 4 | `prefetch_buffer_i.fifo_i` | `ibex_fetch_fifo` | |
| 3 | `if_stage_i.compressed_decoder_i` | `ibex_compressed_decoder` | |
| 3 | `if_stage_i.gen_dummy_instr.dummy_instr_i` | `ibex_dummy_instr` | `DummyInstructions = 1` |
| 3 | `if_stage_i.g_branch_predictor.branch_predict_i` | `ibex_branch_predict` | `BranchPredictor = 1` |
| 2 | `u_ibex_core.id_stage_i` | `ibex_id_stage` | |
| 3 | `id_stage_i.decoder_i` | `ibex_decoder` | |
| 3 | `id_stage_i.controller_i` | `ibex_controller` | |
| 2 | `u_ibex_core.ex_block_i` | `ibex_ex_block` | |
| 3 | `ex_block_i.alu_i` | `ibex_alu` | |
| 3 | `ex_block_i.gen_multdiv_slow.multdiv_i` | `ibex_multdiv_slow` | `RV32M = RV32MSlow` |
| 3 | `ex_block_i.gen_multdiv_fast.multdiv_i` | `ibex_multdiv_fast` | `RV32M ∈ {Fast, SingleCycle}` |
| 2 | `u_ibex_core.g_cheriot_ex.u_ibex_cheriot_ex` | `ibex_cheriot_ex` | `BaseIsa = BaseIsaRV32IorCHERIoT` |
| 2 | `u_ibex_core.load_store_unit_i` | `ibex_load_store_unit` | |
| 2 | `u_ibex_core.wb_stage_i` | `ibex_wb_stage` | |
| 2 | `u_ibex_core.cs_registers_i` | `ibex_cs_registers` | |
| 3 | `cs_registers_i.u_*_csr` | `ibex_csr` | |
| 3 | `cs_registers_i.mcycle_counter_i`, `minstret_counter_i`, `gen_cntrs[i].mcounters_variable_i` | `ibex_counter` | |
| 2 | `u_ibex_core.g_pmp.pmp_i` | `ibex_pmp` | `PMPEnable = 1` |
| 1 | `gen_regfile_ff.register_file_i` | `ibex_register_file_ff` | `RegFile = RegFileFF` |
| 1 | `gen_regfile_fpga.register_file_i` | `ibex_register_file_fpga` | `RegFile = RegFileFPGA` |
| 1 | `gen_regfile_latch.register_file_i` | `ibex_register_file_latch` | `RegFile = RegFileLatch` |
| 1 | `gen_rams.gen_rams_inner[way].*.tag_bank`, `data_bank` | `prim_ram_1p` / `prim_ram_1p_scr` | `ICache = 1` |
| 1 | `gen_lockstep.u_ibex_lockstep` | `ibex_lockstep` | `SecureIbex = 1` |
| 1 | `gen_cheriot_trvk.i_ibex_trvk` | `ibex_trvk` | `BaseIsa = BaseIsaRV32IorCHERIoT` |

## 1.4 Parameter suy ra bên trong

Ngoài parameter của `ibex_top` (xem HAS mục 4), các localparam sau quyết định cấu trúc phần cứng:

| Localparam | Định nghĩa | Nơi khai báo | Tác động |
|---|---|---|---|
| `Lockstep` | `SecureIbex` | `ibex_top` | Tạo `ibex_lockstep` |
| `ResetAll` | `Lockstep` | `ibex_top` | Mọi flop datapath có reset (nhánh `g_*_ra` thay cho `g_*_nr`) |
| `DummyInstructions` | `SecureIbex` | `ibex_top` | Tạo `ibex_dummy_instr`, thanh ghi x0 ẩn trong RF |
| `RegFileECC` | `0` | `ibex_top` | Core chính không có ECC trên RF |
| `RegFileLockstepECC` | `Lockstep` | `ibex_top` | Shadow core trong lockstep được elaborate với `RegFileECC = 1` |
| `MaxOutstandingDSideAccesses` | `2` | `ibex_top` | Số request data tối đa đang chờ, cũng là `NumOutstanding` của TRVK |
| `PMPNumChan` | `3` | `ibex_core` | 3 kênh PMP: `PMP_I`, `PMP_I2`, `PMP_D` |
| `DataIndTiming` | `SecureIbex` | `ibex_core` | Cho phép chế độ data-independent timing (`cpuctrlsts.data_ind_timing`) |
| `PCIncrCheck` | `SecureIbex` | `ibex_core` | Kiểm tra PC tăng đúng (`g_secure_pc`), lỗi gây `pc_mismatch_alert` |
| `ShadowCSR` | `0` | `ibex_core` | Không dùng shadow copy cho CSR thường |
| `NUM_REQS` | `2` | `ibex_prefetch_buffer` | Số request instruction đang chờ |

## 1.5 Nguyên tắc thiết kế chung

1. **Không có speculative data access.** LSU chỉ phát request cho lệnh đang ở ID đã qua mọi kiểm tra. Vì vậy data bus có tối đa 2 request đang chờ (một lệnh misaligned hoặc một CLC/CSC tách thành 2 word).
2. **Instruction fetch là speculative.** Prefetch tiếp tục phát request tuần tự. Khi có branch, response của request cũ bị bỏ qua (`discard_req_q`).
3. **Một nguồn ghi RF mỗi chu kỳ.** WB chọn giữa kết quả ID/EX và dữ liệu load (`rf_we_lsu`).
4. **Exception chính xác (precise).** Controller chỉ nhận exception của lệnh đang ở ID hoặc của load/store đang ở WB, rồi flush toàn bộ pipeline trong state `FLUSH`.
5. **Reset.** Mặc định các flop datapath không có reset (để giảm diện tích). Khi `ResetAll = 1`, mọi flop được reset để lockstep so sánh được ngay từ đầu.
