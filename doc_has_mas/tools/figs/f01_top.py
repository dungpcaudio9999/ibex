"""Figures for the ibex_top and ibex_core integration chapters."""
from diagram_lib import Diagram


def fig_top_level():
    d = Diagram("ibex_top block diagram", 1330, 800)
    d.frame("f", 150, 20, 1010, 760, "ibex_top")
    d.box("cg", 190, 60, 150, 60, "core_clock_gate_i\n(prim_clock_gating)")
    d.box("busy", 190, 150, 150, 40, "core_busy_q", "reg")
    d.box("core", 420, 60, 300, 330, "u_ibex_core\n(ibex_core)", font=13, bold=True)
    d.box("rf", 420, 440, 300, 70, "register_file_i\n(ibex_register_file_ff | _fpga | _latch)")
    d.box("ic", 190, 420, 170, 120, "gen_rams[way]\ntag_bank, data_bank\n(prim_ram_1p |\nprim_ram_1p_scr)",
          "mem")
    d.box("scr", 190, 600, 170, 80, "gen_scramble\nscramble_key_q, nonce_q\nscramble_req_q,\n"
          "scramble_key_valid_q", "reg", font=10)
    d.box("trvk", 780, 200, 160, 120, "i_ibex_trvk\n(ibex_trvk)\nchỉ khi BaseIsa =\nRV32IorCHERIoT")
    d.box("ls", 420, 560, 300, 100, "gen_lockstep.u_ibex_lockstep\n(ibex_lockstep)\nshadow ibex_core"
          " + RF (ECC) + comparator", dashed=True)
    d.box("al", 780, 600, 160, 70, "OR alert\nminor / major_internal /\nmajor_bus")
    # clock / busy
    d.line([(340, 90), (420, 90)], "clk")
    d.line([(420, 170), (340, 170)], "core_busy_d", label_at=(380, 160))
    d.line([(265, 150), (265, 120)], "")
    d.text(None, 270, 125, 80, 22, "clock_en", font=9, align="left")
    # core <-> rf / icache / scramble
    d.line([(570, 390), (570, 440)], "", both=True)
    d.text(None, 575, 400, 160, 30, "rf_raddr_a/b, rf_rdata_a/b, rf_rcap_a/b\nrf_waddr_wb, "
           "rf_wdata_wb, rf_wcap, rf_we_wb", font=8, align="left")
    d.line([(420, 330), (370, 330), (370, 480), (360, 480)], "", both=True)
    d.text(None, 245, 345, 120, 40, "ic_tag_*, ic_data_*\n(req/write/addr/\nwdata/rdata)", font=8)
    d.line([(275, 600), (275, 540)], "key/nonce", label_at=(240, 570))
    d.line([(420, 355), (395, 355), (395, 640), (360, 640)], "ic_scr_key_req",
           label_at=(330, 595), dashed=True)
    # buses
    d.line([(720, 90), (1150, 90)], "", both=True)
    d.line([(720, 260), (780, 260)], "", both=True)
    d.text(None, 722, 230, 60, 28, "trvk_*\n(core side)", font=8)
    d.line([(940, 240), (1150, 240)], "", both=True)
    d.line([(940, 300), (1150, 300)], "", both=True)
    d.line([(1150, 275), (940, 275)], "")
    d.line([(720, 170), (1150, 170)], "")
    # lockstep, alerts
    d.line([(420, 375), (405, 375), (405, 610), (420, 610)], "", dashed=True)
    d.text(None, 300, 685, 118, 40, "", font=8)
    d.text(None, 408, 520, 110, 30, "bản sao I/O của core\n(qua prim_buf)", font=8, align="left")
    d.line([(720, 360), (760, 360), (760, 625), (780, 625)], "core_alert_*",
           label_at=(800, 380))
    d.line([(860, 320), (860, 600)], "revbm_*_error", label_at=(905, 450))
    d.line([(720, 610), (780, 610)], "")
    d.line([(940, 635), (1150, 635)], "")
    d.line([(570, 660), (570, 730), (1150, 730)], "")
    d.line([(265, 60), (265, 40), (1150, 40)], "")
    d.line([(275, 680), (275, 760), (1150, 760)], "")
    # left inputs
    for y, lab, x2 in [(80, "clk_i", 190), (105, "test_en_i", 190), (210, "hart_id_i, boot_addr_i", 420),
                       (250, "fetch_enable_i,\nmcounteren_writable_i", 420),
                       (290, "irq_*_i, irq_nm_i,\ndebug_req_i", 420), (320, "cheriot_enable_i", 420),
                       (480, "ram_cfg_icache_*_i", 190), (640, "scramble_key_i, nonce_i,\nkey_valid_i", 190)]:
        d.text(None, 0, y - 16, 145, 32, lab, font=9, align="right")
        if x2 == 420 and y in (210, 250, 290, 320):
            d.line([(147, y), (420, y)])
        else:
            d.line([(147, y), (x2, y)])
    d.text(None, 0, 125, 145, 24, "rst_ni → mọi flop\nscan_rst_ni → lockstep", font=8, align="right")
    # right outputs
    for y, lab in [(40, "core_sleep_o"), (90, "instr_req/addr_o, instr_gnt/rvalid/\nrdata/rdata_intg/err_i"),
                   (170, "crash_dump_o,\ndouble_fault_seen_o"), (240, "data_* (OBI) + data_tag_*"),
                   (275, "trvk_heap_base_addr_i"), (300, "trvk_revbm_*"),
                   (635, "alert_minor_o, alert_major_\ninternal_o, alert_major_bus_o"),
                   (730, "lockstep_cmp_en_o, *_shadow_o"), (760, "scramble_req_o")]:
        d.text(None, 1162, y - 16, 168, 32, lab, font=9, align="left")
    return d


def fig_core_detail():
    """ibex_core: pipeline registers, inter-stage signals and sideband blocks."""
    d = Diagram("ibex_core detailed", 1500, 900)
    d.frame("f", 10, 10, 1480, 880, "ibex_core")
    # IF column
    d.frame("if", 30, 50, 330, 560, "if_stage_i (IF)", font=11, kind="group")
    d.box("pcm", 50, 95, 290, 60, "PC mux → fetch_addr_n\n(pc_mux_i, exc_pc_mux_i)", "mux", font=10)
    d.box("pf", 50, 180, 290, 60, "prefetch_buffer_i | icache_i\n(NUM_REQS = 2)")
    d.box("cd", 50, 270, 290, 55, "compressed_decoder_i\n(RV32C / Zca / Zcb / Zcmp → 32 bit)")
    d.box("dm", 50, 350, 135, 50, "dummy_instr_i\n(DummyInstr.)", dashed=True, font=10)
    d.box("bp", 205, 350, 135, 50, "branch_predict_i\n(BranchPredictor)", dashed=True, font=10)
    d.box("ifid", 50, 430, 290, 75, "IF/ID register\ninstr_valid_id_q, instr_rdata_id_o,\n"
          "instr_rdata_c_id_o, pc_id_o, ...", "reg", font=10)
    d.line([(195, 155), (195, 180)])
    d.line([(195, 240), (195, 270)])
    d.line([(195, 325), (195, 430)])
    d.line([(50, 210), (35, 210), (35, 690)], "", both=True)
    d.text(None, 40, 660, 300, 40, "instr_req_o / gnt / rvalid / addr / rdata / err\n"
           "(instr_req gated bởi fetch_enable_i)", font=9, align="left")
    # ID/EX column
    d.frame("id", 390, 50, 640, 560, "id_stage_i + ex_block_i + u_ibex_cheriot_ex (ID/EX)",
            font=11, kind="group")
    d.box("ctl", 410, 95, 190, 90, "controller_i\n(ibex_controller)\nctrl_fsm_cs")
    d.box("dec", 410, 215, 190, 70, "decoder_i\n(ibex_decoder)")
    d.box("opm", 410, 320, 190, 70, "operand / imm mux\n+ WB forwarding", "mux", font=10)
    d.box("alu", 640, 95, 170, 70, "alu_i (ibex_alu)\nadder, shift, logic,\ncompare, RV32B",
          font=10)
    d.box("md", 640, 190, 170, 60, "multdiv_i\n(fast | slow)", font=10)
    d.box("cx", 640, 280, 170, 90, "u_ibex_cheriot_ex\nbounds / perm check,\nset bounds, PCC",
          font=10, dashed=True)
    d.box("bt", 840, 95, 170, 60, "branch target ALU\n(BranchTargetALU)", dashed=True, font=10)
    d.box("imd", 840, 190, 170, 60, "imd_val_q[2]\n(multdiv state)", "reg", font=10)
    d.box("idfsm", 840, 280, 170, 60, "id_fsm_q\nFIRST / MULTI_CYCLE", "reg", font=10)
    d.box("lsu", 640, 450, 370, 80, "load_store_unit_i (ibex_load_store_unit)\nls_fsm_cs, rdata_q, "
          "cap_rx_fsm_q", font=10)
    d.box("pmp", 640, 560, 180, 45, "pmp_i (ibex_pmp)\nPMP_I, PMP_I2, PMP_D", dashed=True, font=9)
    d.line([(340, 465), (375, 465), (375, 250), (410, 250)], "")
    d.text(None, 55, 510, 280, 16, "→ instr_rdata_id, instr_valid_id (tới decoder_i)", font=8,
           align="left")
    d.line([(410, 140), (340, 140)], "pc_set, pc_mux_id,\nexc_pc_mux_id", label_at=(375, 75))
    d.line([(505, 215), (505, 185)])
    d.line([(600, 250), (620, 250)], arrow=False)
    d.line([(600, 355), (620, 355), (620, 130), (640, 130)])
    d.line([(620, 220), (640, 220)])
    d.line([(620, 325), (640, 325)])
    d.text(None, 548, 395, 150, 30, "operand_a/b, imm,\nalu / md / cheriot op", font=8)
    d.line([(810, 220), (840, 220)], "", both=True)
    d.line([(725, 370), (725, 450)], "lsu_req / addr / wdata\n(chọn bởi cheriot_ex)",
           label_at=(820, 410))
    d.line([(725, 530), (725, 560)])
    d.line([(925, 95), (925, 36), (22, 36), (22, 125), (50, 125)],
           "branch_target_ex (+ csr_mtvec, csr_mepc, csr_depc từ CSR)", label_at=(470, 36))
    # WB column
    d.frame("wbf", 1060, 50, 410, 560, "wb_stage_i (WB)", font=11, kind="group")
    d.box("wbr", 1080, 95, 370, 80, "WritebackStage = 1: rf_we_wb_q, rf_waddr_wb_q,\n"
          "rf_wdata_wb_q, wb_instr_type_q, wb_pc_q\nWritebackStage = 0: pass-through", "reg",
          font=10)
    d.line([(1030, 135), (1080, 135)])
    d.text(None, 1080, 180, 185, 50, "từ ID/EX: rf_wdata_id,\nrf_waddr_id, rf_we_id,\nen_wb, "
           "instr_type_wb", font=8, align="left")
    d.box("wmux", 1080, 240, 370, 50, "rf_wdata_wb = rf_we_lsu ? rf_wdata_lsu : rf_wdata_wb_q",
          "mux", font=10)
    d.box("cnt", 1080, 320, 370, 50, "instr_done_wb → minstret, perf counters, RVFI", font=10)
    d.line([(1265, 175), (1265, 240)])
    d.line([(1010, 490), (1300, 490), (1300, 290)], "rf_wdata_lsu,\nlsu_resp_valid",
           label_at=(1200, 470))
    d.line([(1450, 265), (1475, 265), (1475, 640), (505, 640), (505, 390)],
           "rf_wdata_fwd_wb (forwarding, chỉ khi WritebackStage = 1)", label_at=(1150, 640),
           dashed=True)
    d.line([(1450, 280), (1462, 280), (1462, 820), (1440, 820)], "")
    d.text(None, 1250, 805, 190, 30, "rf_waddr_wb_o, rf_wdata_wb_o,\nrf_we_wb_o → register file",
           font=8, align="right")
    # CSR, data bus
    d.box("csr", 390, 700, 640, 70, "cs_registers_i (ibex_cs_registers)\nCSR file, counters, PMP CSR, "
          "debug CSR, CHERIoT SCR, mstack, cpuctrlsts", font=10)
    d.line([(450, 390), (450, 700)], "", both=True)
    d.text(None, 453, 660, 140, 30, "csr_access, csr_op,\ncsr_addr, csr_rdata", font=8,
           align="left")
    d.line([(760, 605), (760, 700)], "", both=True)
    d.text(None, 763, 665, 100, 20, "csr_pmp_cfg/addr", font=8, align="left")
    d.line([(1010, 515), (1045, 515), (1045, 840)], "")
    d.text(None, 700, 790, 340, 50, "data_req_o (= data_req_out & ~pmp_req_err[PMP_D]),\n"
           "data_we / be / addr / wdata_o, data_gnt / rvalid / rdata / err_i", font=9,
           align="right")
    d.text(None, 30, 800, 600, 70, "Ranh giới flop: IF/ID register (trong if_stage), imd_val_q và "
           "id_fsm_q (trong ID), thanh ghi WB (khi WritebackStage = 1), state của LSU. "
           "Decode, đọc RF, ALU/MD, kiểm tra CHERIoT và phát request LSU nằm trong cùng "
           "một chu kỳ ID/EX.", font=9, align="left")
    return d
