# 2. Package và kiểu dữ liệu dùng chung

Hai package `ibex_pkg` (`rtl/ibex_pkg.sv`) và `ibex_cheriot_pkg` (`rtl/ibex_cheriot_pkg.sv`) định nghĩa mọi enum, struct và hằng số mà các module dùng chung. Khi hiện thực lại, cần giữ nguyên **mã hóa** (encoding) của các enum ghi rõ giá trị, vì chúng xuất hiện trực tiếp trên CSR hoặc trên bus. Với các enum không ghi giá trị, chỉ thứ tự liệt kê quyết định mã hóa, nên có thể đổi tự do.

## 2.1 Enum cấu hình

| Kiểu | Giá trị | Dùng ở |
|---|---|---|
| `base_isa_e` | `BaseIsaRV32I = 0`, `BaseIsaRV32IorCHERIoT = 1` | Mọi module có logic CHERIoT |
| `regfile_e` | `RegFileFF = 0`, `RegFileFPGA = 1`, `RegFileLatch = 2` | `ibex_top` |
| `rv32m_e` | `RV32MNone = 0`, `RV32MSlow = 1`, `RV32MFast = 2`, `RV32MSingleCycle = 3` | decoder, ex_block |
| `rv32b_e` | `RV32BNone = 0`, `RV32BBalanced = 1`, `RV32BOTEarlGrey = 2`, `RV32BFull = 3` | decoder, ALU |
| `rv32zc_e` | `RV32Zca = 0`, `RV32ZcaZcb = 1`, `RV32ZcaZcmp = 2`, `RV32ZcaZcbZcmp = 3` | compressed decoder |

## 2.2 Opcode và toán tử

`opcode_e` (7 bit, mã hóa cố định theo ISA): `OPCODE_LOAD 0x03`, `OPCODE_MISC_MEM 0x0F`, `OPCODE_OP_IMM 0x13`, `OPCODE_AUIPC 0x17`, `OPCODE_STORE 0x23`, `OPCODE_OP 0x33`, `OPCODE_LUI 0x37`, `OPCODE_BRANCH 0x63`, `OPCODE_JALR 0x67`, `OPCODE_JAL 0x6F`, `OPCODE_SYSTEM 0x73`. CHERIoT thêm `OPCODE_CHERI 0x5B` và `OPCODE_AUICGP 0x7B`.

`alu_op_e` (7 bit) liệt kê mọi phép của ALU, chia nhóm:

| Nhóm | Toán tử |
|---|---|
| Arithmetic | `ALU_ADD`, `ALU_SUB` |
| Logic | `ALU_XOR`, `ALU_OR`, `ALU_AND`, `ALU_XNOR`, `ALU_ORN`, `ALU_ANDN` |
| Shift | `ALU_SRA`, `ALU_SRL`, `ALU_SLL`, `ALU_SRO`, `ALU_SLO`, `ALU_ROR`, `ALU_ROL`, `ALU_GREV`, `ALU_GORC`, `ALU_SHFL`, `ALU_UNSHFL`, `ALU_XPERM_N/B/H`, `ALU_SH1ADD/SH2ADD/SH3ADD` |
| Compare (branch) | `ALU_LT`, `ALU_LTU`, `ALU_GE`, `ALU_GEU`, `ALU_EQ`, `ALU_NE` |
| Min/max | `ALU_MIN`, `ALU_MINU`, `ALU_MAX`, `ALU_MAXU` |
| Pack, sign-extend | `ALU_PACK`, `ALU_PACKU`, `ALU_PACKH`, `ALU_SEXTB`, `ALU_SEXTH` |
| Bit count | `ALU_CLZ`, `ALU_CTZ`, `ALU_CPOP` |
| Set-less-than | `ALU_SLT`, `ALU_SLTU` |
| Ternary | `ALU_CMOV`, `ALU_CMIX`, `ALU_FSL`, `ALU_FSR` |
| Single-bit | `ALU_BSET`, `ALU_BCLR`, `ALU_BINV`, `ALU_BEXT` |
| Bit compress | `ALU_BCOMPRESS`, `ALU_BDECOMPRESS` |
| Bit field place | `ALU_BFP` |
| Carry-less multiply | `ALU_CLMUL`, `ALU_CLMULR`, `ALU_CLMULH` |
| CRC | `ALU_CRC32_B/H/W`, `ALU_CRC32C_B/H/W` |

Các toán tử khác:

| Kiểu | Giá trị |
|---|---|
| `md_op_e` | `MD_OP_MULL`, `MD_OP_MULH`, `MD_OP_DIV`, `MD_OP_REM` |
| `csr_op_e` | `CSR_OP_READ`, `CSR_OP_WRITE`, `CSR_OP_SET`, `CSR_OP_CLEAR` |
| `priv_lvl_e` | `PRIV_LVL_M = 2'b11`, `PRIV_LVL_H = 2'b10`, `PRIV_LVL_S = 2'b01`, `PRIV_LVL_U = 2'b00` (chỉ dùng M và U) |
| `x_debug_ver_e` | `XDEBUGVER_NO = 0`, `XDEBUGVER_STD = 4`, `XDEBUGVER_NONSTD = 15` (giá trị trường `dcsr.xdebugver`) |

## 2.3 Tín hiệu chọn của datapath

| Kiểu | Giá trị | Ý nghĩa |
|---|---|---|
| `op_a_sel_e` | `OP_A_REG_A`, `OP_A_FWD`, `OP_A_CURRPC`, `OP_A_IMM` | Nguồn operand A của ALU: RF port A, giá trị forward, PC hiện tại, immediate A |
| `imm_a_sel_e` | `IMM_A_Z`, `IMM_A_ZERO` | Immediate A: zimm 5 bit của lệnh CSR, hoặc 0 |
| `op_b_sel_e` | `OP_B_REG_B`, `OP_B_IMM` | Nguồn operand B: RF port B, hoặc immediate B |
| `imm_b_sel_e` | `IMM_B_I`, `IMM_B_S`, `IMM_B_B`, `IMM_B_U`, `IMM_B_J`, `IMM_B_INCR_PC`, `IMM_B_INCR_ADDR` | Immediate B theo định dạng lệnh. `INCR_PC` = 2 hoặc 4 (lệnh nén hay không), `INCR_ADDR` = 4 (phần 2 của truy cập misaligned) |
| `rf_wd_sel_e` | `RF_WD_EX`, `RF_WD_CSR` | Dữ liệu ghi RF: kết quả EX hoặc dữ liệu đọc CSR |
| `wb_instr_type_e` | `WB_INSTR_LOAD`, `WB_INSTR_STORE`, `WB_INSTR_OTHER` | Loại lệnh ở WB |

## 2.4 Điều khiển luồng lệnh

| Kiểu | Giá trị |
|---|---|
| `ctrl_fsm_e` (4 bit) | `RESET`, `BOOT_SET`, `WAIT_SLEEP`, `SLEEP`, `FIRST_FETCH`, `DECODE`, `FLUSH`, `IRQ_TAKEN`, `DBG_TAKEN_IF`, `DBG_TAKEN_ID` |
| `pc_sel_e` (3 bit) | `PC_BOOT`, `PC_JUMP`, `PC_EXC`, `PC_ERET`, `PC_DRET`, `PC_BP` |
| `exc_pc_sel_e` (2 bit) | `EXC_PC_EXC`, `EXC_PC_IRQ`, `EXC_PC_DBD`, `EXC_PC_DBG_EXC` |
| `instr_exp_e` (2 bit) | `INSTR_NOT_EXPANDED`, `INSTR_EXPANDED`, `INSTR_EXPANDED_COMMIT`, `INSTR_EXPANDED_LAST` (micro-op của lệnh Zcmp) |
| `dbg_cause_e` (3 bit, cố định) | `DBG_CAUSE_NONE = 0`, `EBREAK = 1`, `TRIGGER = 2`, `HALTREQ = 3`, `STEP = 4` (ghi vào `dcsr.cause`) |
| `nmi_int_cause_e` (5 bit) | `NMI_INT_CAUSE_ECC = 0` |

## 2.5 Interrupt và exception cause

`irqs_t` gom các interrupt có thể mask theo đúng vị trí bit trong `mip`/`mie`:

| Trường | Độ rộng | Bit `mip` |
|---|---|---|
| `irq_software` | 1 | 3 |
| `irq_timer` | 1 | 7 |
| `irq_external` | 1 | 11 |
| `irq_fast` | 15 | 30:16 |

`exc_cause_t = {irq_int, irq_ext, lower_cause[4:0]}` là dạng nén của `mcause`. Khi đọc `mcause`, CSR tạo ra giá trị 32 bit như sau (`ibex_cs_registers`):

$$\text{mcause} = \{\,irq\_ext \lor irq\_int,\; irq\_int\,?\,26'h3FFFFFF : 26'h0,\; lower\_cause\,\}$$

| Hằng | `irq_ext` | `irq_int` | `lower_cause` | `mcause` |
|---|---|---|---|---|
| `ExcCauseIrqSoftwareM` | 1 | 0 | 3 | `0x80000003` |
| `ExcCauseIrqTimerM` | 1 | 0 | 7 | `0x80000007` |
| `ExcCauseIrqExternalM` | 1 | 0 | 11 | `0x8000000B` |
| Fast IRQ *i* | 1 | 0 | `{1, i[3:0]}` | `0x80000010 + i` |
| `ExcCauseIrqNm` (NMI ngoài) | 1 | 0 | 31 | `0x8000001F` |
| NMI nội (ECC) | 0 | 1 | `NMI_INT_CAUSE_ECC` | `0xFFFFFFE0` |
| `ExcCauseInsnAddrMisa` | 0 | 0 | 0 | 0 |
| `ExcCauseInstrAccessFault` | 0 | 0 | 1 | 1 |
| `ExcCauseIllegalInsn` | 0 | 0 | 2 | 2 |
| `ExcCauseBreakpoint` | 0 | 0 | 3 | 3 |
| `ExcCauseLoadAddrMisaligned` | 0 | 0 | 4 | 4 |
| `ExcCauseLoadAccessFault` | 0 | 0 | 5 | 5 |
| `ExcCauseStoreAddrMisaligned` | 0 | 0 | 6 | 6 |
| `ExcCauseStoreAccessFault` | 0 | 0 | 7 | 7 |
| `ExcCauseEcallUMode` | 0 | 0 | 8 | 8 |
| `ExcCauseEcallMMode` | 0 | 0 | 11 | 11 |
| `ExcCauseCheriFault` | 0 | 0 | 28 | 28 |

## 2.6 PMP

| Kiểu | Định nghĩa |
|---|---|
| `PMP_MAX_REGIONS` | 16 |
| `PMP_CFG_W` | 8 |
| `PMP_ADDR_MSB` / `PMP_ADDR_LSB` | 33 / 2 (địa chỉ vật lý 34 bit, `pmpaddr` lưu bit 33:2) |
| Chỉ số kênh | `PMP_I = 0` (fetch), `PMP_I2 = 1` (halfword thứ hai của fetch), `PMP_D = 2` (data) |
| `pmp_req_e` | `PMP_ACC_EXEC = 2'b00`, `PMP_ACC_WRITE = 2'b01`, `PMP_ACC_READ = 2'b10` |
| `pmp_cfg_mode_e` | `PMP_MODE_OFF = 0`, `TOR = 1`, `NA4 = 2`, `NAPOT = 3` |
| `pmp_cfg_t` | `{lock, mode[1:0], exec, write, read}` (5 bit lưu, trường `pmpcfg` 8 bit) |
| `pmp_mseccfg_t` | `{rlb, mmwp, mml}` |
| Reset mặc định | `PmpCfgRst` = mọi region OFF, `PmpAddrRst` = 0, `PmpMseccfgRst` = 0 |

## 2.7 Hằng số ICache và scrambling

| Hằng | Giá trị | Công thức |
|---|---|---|
| `BUS_SIZE` / `BUS_BYTES` / `BUS_W` | 32 / 4 / 2 | |
| `IC_SIZE_BYTES` | 4096 | |
| `IC_NUM_WAYS` | 2 | |
| `IC_LINE_SIZE` / `IC_LINE_BYTES` / `IC_LINE_W` | 64 / 8 / 3 | |
| `IC_NUM_LINES` | 256 | `IC_SIZE_BYTES / IC_NUM_WAYS / IC_LINE_BYTES` |
| `IC_LINE_BEATS` / `IC_LINE_BEATS_W` | 2 / 1 | `IC_LINE_BYTES / BUS_BYTES` |
| `IC_INDEX_W` / `IC_INDEX_HI` | 8 / 10 | |
| `IC_TAG_SIZE` | 22 | `ADDR_W − IC_INDEX_W − IC_LINE_W + 1` (21 bit tag + 1 bit valid) |
| `IC_OUTPUT_BEATS` | 2 | số halfword mỗi beat bus |
| `IC_DATA_ECC_SIZE` / `IC_TAG_ECC_SIZE` | 7 / 6 | |
| `SCRAMBLE_KEY_W` / `SCRAMBLE_NONCE_W` | 128 / 64 | |

## 2.8 Bảo mật và hằng ngẫu nhiên

| Hằng / kiểu | Giá trị |
|---|---|
| `ibex_mubi_t` | `logic [3:0]`. `IbexMuBiOn = 4'b0101`, `IbexMuBiOff = 4'b1010`. Bit 0 luôn bằng 1 khi On, nên cấu hình không secure chỉ cần xét bit 0 |
| `lfsr_seed_t` / `RndCnstLfsrSeedDefault` | 32 bit / `32'hac533bf4` |
| `lfsr_perm_t` / `RndCnstLfsrPermDefault` | 32 × 5 bit / `160'h1e35ecba467fd1b12e958152c04fa43878a8daed` |
| `RndCnstIbexKeyDefault` | `128'h14e8cecae3040d5e12286bb3cc113298` |
| `RndCnstIbexNonceDefault` | `64'hf79780bc735f3843` |
| `CSR_MARCHID_CHERIOT_VALUE` | `32'hce1` (giá trị `marchid` khi CHERIoT bật) |
| `CSR_MARCHID_VALUE` | `{1'b0, 31'd22}` |

## 2.9 Struct interface

| Struct | Trường |
|---|---|
| `crash_dump_t` | `current_pc`, `next_pc`, `last_data_addr`, `exception_pc`, `exception_addr` (5 × 32 bit) |
| `core2rf_t` | `dummy_instr_id`, `raddr_a`, `waddr_a`, `we_a`, `raddr_b` (dùng trong lockstep) |
| `ls_fsm_e` (4 bit) | `IDLE`, `WAIT_GNT_MIS`, `WAIT_RVALID_MIS`, `WAIT_GNT`, `WAIT_RVALID_MIS_GNTS_DONE`, `CTX_WAIT_GNT1`, `CTX_WAIT_GNT2`, `CTX_WAIT_RESP` |
| `cap_rx_fsm_t` (3 bit) | `CRX_IDLE`, `CRX_WAIT_RESP1`, `CRX_WAIT_RESP2` |

Các kiểu của `ibex_cheriot_pkg` (định dạng capability, hàm nén/giải nén bounds) được trình bày cùng `ibex_cheriot_ex` ở chương CHERIoT.
