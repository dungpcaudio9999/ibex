# 4. `ibex_core` – tích hợp pipeline

## 4.1 Chức năng

`ibex_core` instance các stage và khối phụ trợ, nối chúng bằng các tín hiệu liên stage, đồng thời hiện thực một số logic "keo" (glue) không thuộc stage nào:

- Tổng hợp `core_busy_o` cho clock gating.
- Chặn instruction request theo `fetch_enable_i`.
- Chọn nguồn request LSU giữa đường RV32 và `ibex_cheriot_ex`.
- Chặn data request khi PMP báo lỗi.
- Kiểm tra response bus có được mong đợi hay không (SecureIbex).
- Sinh/kiểm tra ECC của register file (chỉ khi `RegFileECC = 1`, tức shadow core).
- Tạo địa chỉ và loại truy cập cho 3 kênh PMP, gate PMP khi CHERIoT bật.
- Tạo `crash_dump_o` và các alert.
- Tạo RVFI (chỉ khi define `RVFI`).

Sơ đồ ở mục 1.2 cho thấy các stage và tín hiệu liên stage.

## 4.2 Tín hiệu liên stage chính

| Từ → Tới | Tín hiệu | Ý nghĩa |
|---|---|---|
| IF → ID | `instr_valid_id`, `instr_new_id`, `instr_rdata_id`, `instr_rdata_alu_id`, `instr_rdata_c_id`, `instr_is_compressed_id`, `instr_gets_expanded_id`, `instr_bp_taken_id`, `instr_fetch_err`, `instr_fetch_err_plus2`, `illegal_c_insn_id`, `dummy_instr_id`, `pc_id` | Lệnh đã giải nén cùng trạng thái fetch. `instr_rdata_alu_id` là bản sao của `instr_rdata_id` để giảm fan-out |
| ID → IF | `instr_req_int`, `pc_set`, `pc_mux_id`, `nt_branch_mispredict`, `nt_branch_addr`, `exc_pc_mux_id`, `exc_cause`, `instr_valid_clear`, `id_in_ready`, `icache_inval`, `branch_target_ex` | Điều khiển PC, flush IF/ID, yêu cầu lệnh mới |
| CSR → IF | `csr_mtvec`, `csr_mepc`, `csr_depc`, `dummy_instr_en`, `dummy_instr_mask`, `dummy_instr_seed_en`, `dummy_instr_seed`, `icache_enable` | Địa chỉ trap, cấu hình dummy instruction và ICache |
| ID → EX | `alu_operator_ex`, `alu_operand_a_ex`, `alu_operand_b_ex`, `bt_a_operand`, `bt_b_operand`, `mult_en_ex`, `div_en_ex`, `mult_sel_ex`, `div_sel_ex`, `multdiv_operator_ex`, `multdiv_signed_mode_ex`, `multdiv_operand_a_ex`, `multdiv_operand_b_ex`, `multdiv_ready_id`, `data_ind_timing`, `imd_val_q_ex` | Toán tử và operand |
| EX → ID | `alu_adder_result_ex`, `result_ex`, `branch_target_ex_rv32`, `branch_decision`, `ex_valid`, `imd_val_we_ex`, `imd_val_d_ex` | Kết quả, quyết định branch, trạng thái trung gian của multdiv |
| ID → LSU | `rv32_lsu_req`, `rv32_lsu_we`, `rv32_lsu_type`, `rv32_lsu_sign_ext`, `rv32_lsu_wdata` (qua `ibex_cheriot_ex` khi có CHERIoT) | Request load/store |
| LSU → ID/WB | `lsu_req_done`, `lsu_resp_valid`, `lsu_addr_incr_req`, `lsu_addr_last`, `lsu_load_err`, `lsu_store_err`, `lsu_load_resp_intg_err`, `lsu_store_resp_intg_err`, `rf_wdata_lsu`, `rf_wcap_lsu`, `lsu_busy` | Trạng thái và dữ liệu response |
| ID → WB | `en_wb`, `instr_type_wb`, `instr_perf_count_id`, `rf_waddr_id`, `rf_wdata_id`, `rf_we_id`, `rf_wcap_id`, `dummy_instr_id`, `pc_id` | Thông tin lệnh hoàn tất ID |
| WB → ID | `ready_wb`, `rf_write_wb`, `outstanding_load_wb`, `outstanding_store_wb`, `rf_wdata_fwd_wb`, `rf_wcap_fwd_wb`, `instr_done_wb` | Handshake WB, forwarding |
| ID ↔ CSR | `csr_access`, `csr_op`, `csr_op_en`, `csr_addr`, `csr_wdata`, `csr_rdata`, `illegal_csr_insn_id`, `csr_save_if`, `csr_save_id`, `csr_save_wb`, `csr_restore_mret_id`, `csr_restore_dret_id`, `csr_save_cause`, `csr_mtval`, `priv_mode_id`, `priv_mode_lsu`, `debug_*`, `irqs`, `nmi_mode`, `irq_pending` | Truy cập CSR, cập nhật trạng thái trap |

## 4.3 Tổng hợp `core_busy_o`

- `SecureIbex = 0`: `core_busy_o = (ctrl_busy | if_busy | lsu_busy) ? IbexMuBiOn : IbexMuBiOff`.
- `SecureIbex = 1`: ba tín hiệu được nhân bản 4 lần qua `prim_buf` (`u_fetch_enable_buf`, 12 bit). Với mỗi bit *i* của `ibex_mubi_t`:
  - Nếu `IbexMuBiOn[i] = 1`: `core_busy_o[i] = |{ctrl_busy, if_busy, lsu_busy}` (bản sao *i*).
  - Nếu `IbexMuBiOn[i] = 0`: `core_busy_o[i] = ~|{...}`.

  Một glitch trên một bản sao chỉ làm sai một bit, tạo ra giá trị MuBi không hợp lệ chứ không phải `IbexMuBiOff`. Vì `clock_en` dùng phép so sánh `!= IbexMuBiOff`, clock vẫn tiếp tục chạy.

## 4.4 Chặn fetch theo `fetch_enable_i`

| Cấu hình | `instr_req_gated` | `instr_exec` |
|---|---|---|
| `SecureIbex = 1` | `instr_req_int & (fetch_enable_i == IbexMuBiOn)` | `fetch_enable_i == IbexMuBiOn` |
| `SecureIbex = 0` | `instr_req_int & fetch_enable_i[0]` | `fetch_enable_i[0]` |

`instr_req_gated` đi vào `if_stage_i.req_i`. `instr_exec` vào `id_stage_i.instr_exec_i` để ngăn ID chấp nhận lệnh mới. Assertion `NoExecWhenFetchEnableNotOn` kiểm tra: sau khi fetch bị tắt, ID không còn lệnh hợp lệ mới (hoặc giữ nguyên PC tại thời điểm tắt).

## 4.5 Chọn đường LSU: RV32 và CHERIoT

Khi `BaseIsa = BaseIsaRV32IorCHERIoT`, `ibex_cheriot_ex` nhận request RV32 (`rv32_lsu_*`) và request capability của chính nó, rồi điều khiển `lsu_req`, `lsu_we`, `lsu_addr`, `lsu_type`, `lsu_wdata`, `lsu_wcap`, `lsu_is_cap`, `lsu_sign_ext`, `lsu_cheriot_err`, `lsu_lc_clrperm` tới LSU. `branch_target_ex` cũng được chọn:

$$branch\_target\_ex = (instr\_valid\_id \land instr\_is\_cheriot\_id)\;?\;branch\_target\_ex\_cheriot : branch\_target\_ex\_rv32$$

Khi không có CHERIoT (`gen_no_cheriot_ex`), mọi tín hiệu CHERIoT được gán hằng (`NULL_CAP`, 0) và LSU nhận trực tiếp `rv32_lsu_*`, với `lsu_addr = alu_adder_result_ex`.

## 4.6 Chặn data request theo PMP

$$data\_req\_o = data\_req\_out \land \lnot pmp\_req\_err[PMP\_D]$$

Kiểm tra PMP được tính combinational trên `data_addr_o` của chính request. Request vi phạm không bao giờ ra bus. LSU nhận `pmp_req_err[PMP_D]` qua `data_pmp_err_i` và tự tạo error response (xem chương LSU).

## 4.7 Kiểm tra response mong đợi (SecureIbex)

| Tín hiệu | `SecureIbex = 1` | `SecureIbex = 0` |
|---|---|---|
| `lsu_load_err` | `lsu_load_err_raw & (outstanding_load_wb | expecting_load_resp_id)` | `lsu_load_err_raw` |
| `lsu_store_err` | `lsu_store_err_raw & (outstanding_store_wb | expecting_store_resp_id)` | `lsu_store_err_raw` |
| `rf_we_lsu` | `lsu_rdata_valid & (outstanding_load_wb | expecting_load_resp_id)` | `lsu_rdata_valid` |

Mục đích: một response giả (inject vào bus) khi không có lệnh load/store nào đang chờ sẽ không ghi vào RF và không tạo exception.

## 4.8 ECC của register file (`gen_regfile_ecc`)

Chỉ được generate khi `RegFileECC = 1` (shadow core):

- Ghi: `regfile_ecc_enc` (`prim_secded_inv_39_32_enc`) tạo `rf_wdata_wb_ecc_o` 39 bit. Với CHERIoT, `regfile_cap_ecc_enc` (`prim_secded_inv_64_57_enc`) mã hóa `{22'b0, cap[34:0]}`, chỉ giữ 7 bit kiểm tra: `rf_wcap_ecc_wb_o = {ecc[63:57], cap[34:0]}`.
- Đọc: `regfile_ecc_dec_a/b` và `regfile_cap_ecc_dec_a/b` kiểm tra dữ liệu đọc. Codeword capability được tái tạo bằng cách chèn 22 bit 0 giữa ECC và capability.
- Lỗi:

$$rf\_ecc\_err\_a\_id = (|rf\_ecc\_err\_a \lor (cheriot\_on \land |rf\_cap\_ecc\_err\_a)) \land rf\_ren\_a \land \lnot(rf\_rd\_a\_wb\_match \land rf\_write\_wb)$$

  (tương tự cho port B) và `rf_ecc_err_comb = instr_valid_id & (rf_ecc_err_a_id | rf_ecc_err_b_id)`. Điều kiện `¬(rd_wb_match ∧ write_wb)` loại trừ trường hợp operand được lấy từ forwarding, khi giá trị trong RF có thể chưa được cập nhật. Lỗi ECC capability chỉ tính khi CHERIoT bật, vì khi tắt, phần capability của RF có thể chưa được khởi tạo.
- Không sửa lỗi (no correction): dữ liệu dùng nguyên `rdata[31:0]`, lỗi chỉ tạo alert.

## 4.9 Kênh PMP (`g_pmp`)

| Kênh | Địa chỉ (34 bit) | Loại truy cập | Privilege |
|---|---|---|---|
| `PMP_I` | `{2'b00, pc_if}` | `PMP_ACC_EXEC` | `priv_mode_id` |
| `PMP_I2` | `{2'b00, pc_if + 2}` | `PMP_ACC_EXEC` | `priv_mode_id` |
| `PMP_D` | `{2'b00, data_addr_o}` | `data_we_o ? PMP_ACC_WRITE : PMP_ACC_READ` | `priv_mode_lsu` |

`PMP_I2` kiểm tra halfword thứ hai của lệnh 32 bit, vì lệnh có thể vắt qua ranh giới của một region. `priv_mode_lsu` khác `priv_mode_id` khi `mstatus.MPRV = 1` (load/store dùng privilege `MPP`).

Khi CHERIoT bật (`cheriot_enable_i == IbexMuBiOn`):

- Địa chỉ vào PMP được gate về 0 (`g_pmp_addr_gate`) để comparator không chuyển mạch, tiết kiệm công suất.
- `pmp_req_err` của cả 3 kênh bị ép về 0 (`g_pmp_cheriot_gate`). Kiểm tra capability của CHERIoT thay thế hoàn toàn PMP.

`PMPEnable = 0`: không có `ibex_pmp`, `pmp_req_err = 0`.

## 4.10 CSR write data

`csr_wdata = alu_operand_a_ex`. Decoder chọn operand A là RF port A (CSRRW/S/C) hoặc zimm (CSRRWI/SI/CI, qua `OP_A_IMM` với `IMM_A_Z`). Phép set/clear được thực hiện trong `ibex_cs_registers`.

## 4.11 Crash dump và alert

| Trường `crash_dump_o` | Nguồn |
|---|---|
| `current_pc` | `pc_id` |
| `next_pc` | `pc_if` |
| `last_data_addr` | `lsu_addr_last` |
| `exception_pc` | `csr_mepc` |
| `exception_addr` | `csr_mtval` |

| Alert | Nguồn |
|---|---|
| `alert_minor_o` | `icache_ecc_error` |
| `alert_major_internal_o` | `rf_ecc_err_comb` \| `pc_mismatch_alert` (IF, `PCIncrCheck`) \| `csr_shadow_err` \| `cheriot_fatal_err` (CSR) \| `cheriot_enable_mubi_err` |
| `alert_major_bus_o` | `lsu_load_resp_intg_err` \| `lsu_store_resp_intg_err` \| `instr_intg_err` |

`cheriot_enable_mubi_err = instr_exec & ¬(cheriot_enable_i ∈ {IbexMuBiOn, IbexMuBiOff})`. Điều kiện `instr_exec` tránh báo lỗi trong lúc tín hiệu còn chưa ổn định sau reset.

## 4.12 RVFI

Khi define `RVFI`, core lưu thông tin của lệnh vào các thanh ghi `rvfi_stage_*` (1 tầng khi `WritebackStage = 0`, 2 tầng khi `WritebackStage = 1`) và xuất ra ở chu kỳ lệnh retire. Các tín hiệu mở rộng (`rvfi_ext_*`) phục vụ co-simulation: `mip` trước/sau, NMI, debug request, `mcycle`, HPM counter, lệnh Zcmp được mở rộng. Logic RVFI không ảnh hưởng tới hành vi, nên không cần thiết để hiện thực một core tương đương.

## 4.13 Assertion quan trọng

| Assertion | Nội dung |
|---|---|
| `IllegalParamSecure` | `SecureIbex` yêu cầu `RV32M != RV32MNone` |
| `NoMemResponseWithoutPendingAccess` | `data_rvalid_i` chỉ xuất hiện khi có load/store đang chờ |
| `NoMemRFWriteWithoutPendingLoad` | `rf_we_lsu` chỉ khi có load đang chờ |
| `IbexCsrOpValid` | `csr_op` luôn là một trong 4 giá trị hợp lệ |
| `IbexMuBiSecureOnBottomBitSet` | `IbexMuBiOn[0] = 1`, `IbexMuBiOff[0] = 0` |
| `NoExecWhenFetchEnableNotOn` | Không thực thi lệnh mới khi fetch bị tắt |

## 4.14 Bảng port

{{PORTS:ibex_core.sv:ibex_core}}
