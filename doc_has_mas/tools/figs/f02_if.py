"""Figures for the IF stage chapter."""
from diagram_lib import Diagram


def fig_if_stage():
    d = Diagram("ibex_if_stage block diagram", 1500, 700)
    d.frame("f", 10, 10, 1480, 680, "ibex_if_stage")
    # ---- PC mux --------------------------------------------------------------------
    d.box("pcm", 300, 70, 40, 260, "PC\nmux", "muxv", font=9)
    for y, lab in [(95, "PC_BOOT: {boot_addr_i[31:8], 8'h80}"), (135, "PC_JUMP: branch_target_ex_i"),
                   (175, "PC_ERET: csr_mepc_i"), (215, "PC_DRET: csr_depc_i"),
                   (255, "PC_BP: predict_branch_pc")]:
        d.text(None, 20, y - 10, 255, 20, lab, font=9, align="right")
        d.line([(278, y), (300, y)])
    d.text(None, 205, 276, 60, 14, "PC_EXC", font=9, align="right")
    d.text(None, 225, 40, 200, 24, "pc_mux_internal = (BP taken & !pc_set_i)\n? PC_BP : pc_mux_i",
           font=8)
    d.line([(320, 64), (320, 78)])
    d.box("exc", 40, 400, 220, 110, "exc_pc_mux\nEXC: mtvec base\nIRQ: mtvec base + 4·irq_vec\n"
          "DBD: DmHaltAddr\nDBG_EXC: DmExceptionAddr", font=9)
    d.line([(260, 455), (270, 455), (270, 295), (300, 295)], "exc_pc", label_at=(240, 380))
    d.text(None, 20, 520, 260, 44, "csr_mtvec_i, exc_cause, exc_pc_mux_i,\ncheriot_enable_i "
           "(CHERIoT: luôn mtvec[31:2])", font=8)
    # ---- prefetch addr mux ---------------------------------------------------------------
    d.box("pam", 400, 170, 40, 90, "", "muxv")
    d.line([(340, 195), (400, 195)], "fetch_addr_n", label_at=(370, 182))
    d.line([(380, 380), (380, 240), (400, 240)])
    d.text(None, 320, 380, 120, 16, "nt_branch_addr_i", font=8)
    d.text(None, 395, 145, 60, 20, "branch_req", font=8)
    d.line([(420, 163), (420, 177)])
    # ---- prefetch / icache ---------------------------------------------------------------
    d.box("pf", 490, 120, 200, 200, "gen_prefetch_buffer.\nprefetch_buffer_i\n(ibex_prefetch_buffer)\n"
          "— hoặc —\ngen_icache.icache_i\n(ibex_icache)", bold=True, font=10)
    d.line([(440, 215), (490, 215)], "prefetch_addr", label_at=(465, 300))
    d.text(None, 445, 128, 44, 30, "req_i\nbranch_i", font=8, align="left")
    d.line([(560, 120), (560, 22)], "", both=True)
    d.text(None, 400, 20, 155, 40, "instr_req_o, instr_addr_o,\ninstr_gnt_i, instr_rvalid_i,\n"
           "instr_rdata_i, instr_bus_err_i", font=8, align="right")
    d.box("intg", 610, 40, 190, 46, "g_mem_ecc.u_instr_intg_dec\n(prim_secded_inv_39_32_dec)",
          font=8, dashed=True)
    d.line([(650, 86), (650, 120)], "instr_err", label_at=(670, 102))
    d.line([(700, 22), (700, 40)])
    d.line([(800, 63), (840, 63)], "")
    d.text(None, 842, 52, 150, 22, "instr_intg_err_o", font=8, align="left")
    d.line([(640, 320), (640, 360)], both=True)
    d.text(None, 560, 362, 170, 30, "ic_tag_* / ic_data_* /\nic_scr_key_* (RAM ở ibex_top)", font=8)
    # outputs of fetch unit
    outs = [(150, "fetch_valid"), (190, "fetch_rdata"), (230, "fetch_addr"), (270, "fetch_err, _plus2")]
    for y, lab in outs:
        d.line([(690, y), (760, y)], lab, label_at=(725, y - 9))
    # ---- branch predictor + skid --------------------------------------------------------
    d.box("bp", 760, 120, 170, 200, "g_branch_predictor\nbranch_predict_i\n+ instr_skid_valid_q\n"
          "instr_skid_data_q\ninstr_skid_addr_q\ninstr_skid_bp_taken_q\n\n(BranchPredictor = 0:\nnối thẳng)",
          dashed=True, font=9)
    d.line([(845, 320), (845, 400)], "if_instr_addr,\nif_instr_bus_err", label_at=(905, 360))
    d.line([(790, 320), (790, 350), (720, 350)], "")
    d.text(None, 690, 330, 70, 40, "predict_branch_\ntaken / _pc\n→ PC mux", font=8, align="right")
    # ---- compressed decoder ---------------------------------------------------------------
    d.line([(930, 190), (1000, 190)], "if_instr_rdata", label_at=(965, 205))
    d.box("cd", 1000, 160, 170, 90, "compressed_decoder_i\n(ibex_compressed_decoder)\n"
          "+ FSM Zcmp (cm_state_q)", font=9)
    d.line([(1170, 180), (1210, 180)], "")
    d.line([(960, 190), (960, 80), (1300, 80)], "if_instr_rdata[15:0] (instr_rdata_c, instr_expanded)",
           label_at=(1130, 80))
    d.line([(1085, 160), (1085, 110), (1300, 110)], "is_compressed, gets_expanded, illegal_c_insn",
           label_at=(1190, 110))
    d.line([(930, 150), (950, 150), (950, 130), (1300, 130)], "if_instr_valid",
           label_at=(1240, 140))
    d.line([(930, 290), (1300, 290)], "if_instr_addr (pc_if_o)", label_at=(1050, 290))
    # ---- dummy instruction -------------------------------------------------------------------
    d.box("dm", 1210, 160, 40, 90, "", "muxv")
    d.box("di", 1000, 380, 170, 80, "gen_dummy_instr.\ndummy_instr_i\n(ibex_dummy_instr)", dashed=True,
          font=9)
    d.line([(1170, 400), (1190, 400), (1190, 230), (1210, 230)], "")
    d.line([(1170, 440), (1230, 440), (1230, 243)], "insert_dummy_instr", label_at=(1200, 455))
    d.text(None, 1000, 465, 180, 30, "dummy_instr_en/mask/seed (CSR)\nfetch_valid, id_in_ready_i",
           font=8)
    d.line([(1250, 205), (1300, 205)], "instr_out", label_at=(1275, 192))
    # ---- error logic --------------------------------------------------------------------------
    d.box("err", 760, 400, 220, 130, "Fetch error logic\nif_instr_pmp_err\ncheriot_bound_vio (PCC bounds)\n"
          "cheriot_acc_vio (PCC perms)\nif_instr_err, if_instr_err_plus2", font=9)
    d.line([(980, 510), (1300, 510)], "instr_err_out, err_plus2, cheriot_*_vio", label_at=(1140, 510))
    d.line([(760, 500), (520, 500), (520, 320)], "cheriot_force_uc", dashed=True, label_at=(640, 515))
    d.text(None, 630, 545, 230, 30, "pmp_err_if_i, pmp_err_if_plus2_i,\npcc_cap_i, debug_mode_i", font=8, align="right")
    d.line([(865, 560), (880, 560), (880, 530)])
    # ---- IF/ID register -----------------------------------------------------------------------
    d.box("ifid", 1300, 60, 170, 520, "IF/ID register\n(enable = if_id_pipe_reg_we\n= instr_new_id_d)\n\n"
          "instr_valid_id_q\ninstr_new_id_q\ninstr_rdata_id_o\ninstr_rdata_alu_id_o\ninstr_rdata_c_id_o\n"
          "instr_is_compressed_id_o\ninstr_gets_expanded_id_o\ninstr_expanded_id_o\nillegal_c_insn_id_o\n"
          "instr_fetch_err_o\ninstr_fetch_err_plus2_o\ninstr_fetch_cheriot_*_vio_o\npc_id_o\n"
          "dummy_instr_id_o\ninstr_bp_taken_o", "reg", font=9)
    d.text(None, 1300, 590, 170, 20, "→ ID stage", font=9, bold=True)
    # ---- PC increment check -------------------------------------------------------------------
    d.box("pci", 1000, 600, 250, 60, "g_secure_pc (PCIncrCheck)\npc_if ≠ pc_id + (2|4)\n"
          "→ pc_mismatch_alert_o", dashed=True, font=9)
    d.line([(1300, 630), (1250, 630)], "pc_id_o", label_at=(1275, 620))
    return d


def fig_prefetch_buffer():
    d = Diagram("ibex_prefetch_buffer", 1220, 600)
    d.frame("f", 10, 10, 1200, 580, "ibex_prefetch_buffer")
    d.box("vnr", 40, 60, 330, 60, "valid_new_req = req_i & (fifo_ready | branch_i)\n"
          "& ~rdata_outstanding_q[1]\nvalid_req = valid_req_q | valid_new_req", font=9)
    d.box("vrq", 40, 170, 150, 50, "valid_req_q\n← valid_req & ~gnt", "reg", font=9)
    d.box("drq", 220, 170, 150, 50, "discard_req_q\n← valid_req_q & (branch | q)", "reg", font=8)
    d.line([(115, 120), (115, 170)])
    d.line([(115, 220), (115, 245), (20, 245), (20, 90), (40, 90)], dashed=True)
    d.box("sa", 40, 290, 150, 60, "stored_addr_q\nen = valid_new_req &\n~valid_req_q & ~gnt", "reg", font=8)
    d.box("fa", 220, 290, 150, 60, "fetch_addr_q\n← (branch ? addr_i :\nfetch_addr_q & ~3) + 4", "reg",
          font=8)
    # addr mux
    d.box("am", 450, 230, 40, 150, "", "muxv")
    d.line([(190, 320), (210, 320), (210, 380), (430, 380), (430, 305), (450, 305)])
    d.text(None, 395, 238, 50, 14, "addr_i", font=8, align="right")
    d.line([(420, 255), (450, 255)])
    d.line([(370, 320), (410, 320), (410, 355), (450, 355)])
    d.line([(370, 195), (385, 195), (385, 440)], dashed=True)
    d.text(None, 420, 205, 110, 20, "valid_req_q, branch_i", font=8)
    d.line([(470, 222), (470, 237)])
    d.box("al", 540, 280, 110, 50, "{addr[31:2], 2'b00}", font=9)
    d.line([(490, 305), (540, 305)], "instr_addr", label_at=(515, 292))
    d.line([(650, 305), (700, 305), (700, 40)], "")
    d.line([(370, 90), (720, 90), (720, 40)], "valid_req → instr_req_o", label_at=(560, 90))
    d.text(None, 640, 18, 200, 20, "instr_req_o / instr_addr_o", font=9, bold=True)
    # outstanding
    d.box("out", 40, 440, 380, 110, "rdata_outstanding_q[1:0]\nbranch_discard_q[1:0]\n"
          "set khi valid_req & instr_gnt_i (vị trí thấp nhất còn trống)\n"
          "branch_discard: set khi branch_i lúc request đang chờ\nshift right khi instr_rvalid_i", "reg",
          font=9)
    d.text(None, 430, 450, 220, 36, "instr_gnt_i, instr_rvalid_i,\nbranch_i, discard_req_d", font=8,
           align="left")
    # fifo
    d.box("ff", 760, 200, 260, 220, "fifo_i\n(ibex_fetch_fifo)\nNUM_REQS = 2, DEPTH = 3\n\n"
          "clear_i = branch_i\nin_valid = rvalid &\n~branch_discard_q[0]\nin_addr = addr_i", bold=False,
          font=10)
    d.line([(860, 40), (860, 200)], "instr_rdata_i, instr_err_i, instr_rvalid_i", label_at=(960, 120))
    d.line([(420, 495), (900, 495), (900, 420)], "branch_discard_q[0]", label_at=(580, 495))
    d.line([(760, 400), (720, 400), (720, 540), (420, 540)], "busy_o → fifo_ready", label_at=(600, 540))
    d.text(None, 430, 548, 380, 30, "fifo_ready = ~&(fifo_busy | rdata_outstanding_rev)", font=8)
    for y, lab in [(240, "valid_o"), (280, "rdata_o"), (320, "addr_o"), (360, "err_o, err_plus2_o")]:
        d.line([(1020, y), (1100, y)], "")
        d.text(None, 1102, y - 9, 100, 18, lab, font=9, align="left")
    d.line([(1100, 395), (1020, 395)], "")
    d.text(None, 1102, 386, 100, 18, "ready_i", font=9, align="left")
    d.text(None, 920, 440, 280, 40, "busy_o (prefetch) =\n|rdata_outstanding_q | instr_req_o", font=9)
    return d


def fig_fetch_fifo():
    d = Diagram("ibex_fetch_fifo", 1200, 560)
    d.frame("f", 10, 10, 1180, 540, "ibex_fetch_fifo (DEPTH = NUM_REQS + 1 = 3)")
    d.text(None, 20, 60, 120, 40, "in_valid_i\nin_rdata_i, in_err_i", font=9, align="left")
    d.line([(140, 80), (170, 80), (170, 350)], "")
    for i, y in enumerate([110, 200, 290]):
        d.box(f"e{i}", 200, y, 180, 60, f"entry {i}\nrdata_q[{i}], err_q[{i}]\nvalid_q[{i}]", "reg",
              font=9)
        d.line([(170, y + 30), (200, y + 30)])
    d.line([(290, 290), (290, 260)], "")
    d.line([(290, 200), (290, 170)], "")
    d.text(None, 300, 260, 80, 30, "pop: dịch\nlên 1 entry", font=8, align="left")
    d.box("ctl", 40, 380, 340, 100, "lowest_free_entry, valid_pushed, valid_popped\n"
          "entry_en[i] = (valid_pushed[i+1] & pop_fifo)\n| (in_valid & lowest_free_entry[i] & ~pop_fifo)\n"
          "valid_d = valid_popped & ~clear_i", font=8)
    # aligned
    d.box("ma", 470, 80, 40, 90, "", "muxv")
    d.line([(380, 140), (470, 140)], "rdata_q[0]", label_at=(425, 128))
    d.line([(170, 80), (170, 45), (440, 45), (440, 100), (470, 100)], "in_rdata_i (bypass)", label_at=(300, 45))
    d.text(None, 450, 55, 80, 20, "valid_q[0]", font=8)
    d.box("ua", 580, 200, 220, 70, "rdata_unaligned =\n{valid_q[1] ? rdata_q[1][15:0] :\n"
          "in_rdata[15:0], rdata[31:16]}", font=9)
    d.line([(380, 230), (580, 230)], "rdata_q[1][15:0]", label_at=(500, 218))
    d.line([(510, 125), (540, 125), (540, 255), (580, 255)], "")
    d.text(None, 548, 100, 40, 16, "rdata", font=8)
    d.box("mo", 880, 90, 40, 180, "", "muxv")
    d.line([(540, 125), (880, 125)], "")
    d.line([(800, 235), (880, 235)], "")
    d.text(None, 860, 65, 80, 20, "out_addr_o[1]", font=8)
    d.line([(900, 82), (900, 97)])
    d.line([(920, 180), (1010, 180)], "")
    d.text(None, 1012, 170, 170, 20, "out_rdata_o", font=9, align="left")
    d.box("ve", 580, 310, 340, 90, "out_valid_o: aligned → valid;\nunaligned → unaligned_is_compressed ?"
          " valid : valid_unaligned\nout_err_o / out_err_plus2_o (err_unaligned, err_plus2)\n"
          "is_compressed: rdata[1:0] / rdata[17:16] ≠ 2'b11", font=8)
    d.line([(920, 350), (1010, 350)], "")
    d.text(None, 1012, 340, 170, 20, "out_valid_o, out_err_*", font=9, align="left")
    d.box("ad", 580, 440, 340, 80, "instr_addr_q[31:1]\nen = clear_i | (out_ready_i & out_valid_o)\n"
          "← clear_i ? in_addr_i : instr_addr_q + (2 | 4)", "reg", font=9)
    d.line([(920, 480), (1010, 480)], "")
    d.text(None, 1012, 470, 170, 20, "out_addr_o", font=9, align="left")
    d.line([(1010, 420), (750, 420), (750, 440)], "")
    d.text(None, 1012, 410, 170, 20, "out_ready_i", font=9, align="left")
    d.text(None, 960, 200, 220, 40, "busy_o = valid_q[2:1]\npop_fifo = ready & valid &\n"
           "(~aligned_is_compressed | addr[1])", font=8, align="left")
    return d


def fig_branch_predict():
    d = Diagram("ibex_branch_predict", 1060, 380)
    d.frame("f", 10, 10, 1040, 360, "ibex_branch_predict (tổ hợp)")
    d.text(None, 20, 60, 110, 20, "fetch_rdata_i", font=9, align="left")
    d.line([(110, 70), (150, 70), (150, 285)], "", arrow=False)
    d.box("dec", 190, 40, 220, 80, "instr_j  = opcode == JAL\ninstr_b  = opcode == BRANCH\n"
          "instr_cj = C.J / C.JAL\ninstr_cb = C.BEQZ / C.BNEZ", font=9)
    d.line([(150, 80), (190, 80)])
    for i, (y, lab) in enumerate([(150, "imm_j_type"), (190, "imm_b_type"), (230, "imm_cj_type"),
                                  (270, "imm_cb_type")]):
        d.box(f"i{i}", 190, y, 140, 30, lab, font=9)
        d.line([(150, y + 15), (190, y + 15)])
        d.line([(330, y + 15), (450, y + 15)])
    d.box("m", 450, 140, 40, 170, "", "muxv")
    d.line([(410, 80), (470, 80), (470, 147)], "one-hot", label_at=(440, 66))
    d.box("add", 560, 200, 80, 50, "+", font=14, bold=True)
    d.line([(490, 225), (560, 225)], "branch_imm", label_at=(525, 212))
    d.text(None, 550, 302, 100, 20, "fetch_pc_i", font=9)
    d.line([(600, 302), (600, 250)])
    d.line([(640, 225), (760, 225)], "")
    d.text(None, 762, 215, 200, 20, "predict_branch_pc_o", font=9, align="left")
    d.box("tk", 560, 60, 200, 80, "instr_b_taken =\n(instr_b & imm_b[31])\n| (instr_cb & imm_cb[31])", font=9)
    d.line([(410, 100), (560, 100)])
    d.box("or", 820, 70, 120, 60, "fetch_valid_i &\n(j | cj | b_taken)", font=9)
    d.line([(760, 100), (820, 100)])
    d.line([(940, 100), (1000, 100)])
    d.text(None, 860, 140, 180, 20, "predict_branch_taken_o", font=9)
    return d


def fig_dummy_instr():
    d = Diagram("ibex_dummy_instr", 1150, 440)
    d.frame("f", 10, 10, 1130, 420, "ibex_dummy_instr")
    d.text(None, 20, 50, 160, 30, "dummy_instr_seed_i\ndummy_instr_seed_en_i", font=8, align="left")
    d.box("xs", 190, 50, 60, 40, "XOR", font=9)
    d.line([(150, 70), (190, 70)])
    d.box("sq", 190, 120, 130, 40, "dummy_instr_seed_q", "reg", font=9)
    d.line([(220, 120), (220, 90)])
    d.line([(250, 70), (350, 70), (350, 140), (320, 140)], dashed=True)
    d.box("lf", 380, 50, 170, 90, "lfsr_i (prim_lfsr)\nLfsrDw = LfsrWidth\nStatePermEn = 1\n"
          "en = insert & id_in_ready", font=9)
    d.line([(350, 70), (380, 70)], "seed_d", label_at=(365, 58))
    d.box("ld", 620, 40, 260, 110, "lfsr_data (17 bit)\n[16:15] instr_type\n[14:10] op_b\n"
          "[9:5] op_a\n[4:0] cnt", "reg", font=9)
    d.line([(550, 95), (620, 95)])
    d.box("th", 380, 210, 230, 50, "threshold = cnt &\n{dummy_instr_mask_i, 2'b11}", font=9)
    d.line([(680, 150), (680, 185), (495, 185), (495, 210)], "cnt", label_at=(590, 185))
    d.box("cn", 70, 210, 230, 70, "dummy_cnt_q (5 bit)\nen = en_i & id_in_ready &\n(fetch_valid | insert)\n"
          "← insert ? 0 : +1", "reg", font=8)
    d.box("eq", 380, 310, 230, 50, "insert_dummy_instr =\ndummy_instr_en_i & (cnt_q == thr)", font=9)
    d.line([(185, 280), (185, 335), (380, 335)])
    d.line([(495, 260), (495, 310)])
    d.line([(610, 335), (1000, 335)], "")
    d.text(None, 1000, 325, 140, 20, "insert_dummy_instr_o", font=9, align="left")
    d.line([(495, 360), (495, 395), (40, 395), (40, 245), (70, 245)], dashed=True)
    d.box("bi", 720, 200, 260, 90, "dummy_instr = {set, op_b, op_a,\nopcode, 5'h00 (x0), 7'h33}\n"
          "ADD/MUL/DIV/AND theo instr_type", font=9)
    d.line([(800, 150), (800, 200)])
    d.line([(980, 245), (1000, 245)])
    d.text(None, 1000, 235, 140, 20, "dummy_instr_data_o", font=9, align="left")
    return d


def fig_icache():
    d = Diagram("ibex_icache", 1560, 980)
    d.frame("f", 10, 10, 1540, 960, "ibex_icache")
    # ---------------- IC0 --------------------------------------------------------------
    d.frame("ic0", 30, 50, 420, 520, "IC0: lookup / arbitration", font=11, kind="group")
    d.box("pa", 50, 90, 140, 60, "prefetch_addr_q\n← lookup_grant ? line + 8\n: addr_i", "reg", font=8)
    d.box("lam", 260, 80, 36, 90, "", "muxv")
    d.text(None, 230, 60, 90, 16, "branch_i", font=8)
    d.line([(278, 72), (278, 86)])
    d.line([(190, 140), (260, 140)])
    d.line([(225, 105), (260, 105)])
    d.text(None, 192, 98, 34, 14, "addr_i", font=8, align="left")
    d.box("lr", 50, 200, 380, 70, "lookup_req_ic0 = req_i & ~&fill_busy_q &\n(branch_i | ~lookup_throttle) & "
          "~ecc_write_req\nlookup_throttle = fb_fill_level > FB_THRESHOLD (2)", font=8)
    d.box("arb", 50, 300, 380, 110, "Arbitration tag/data RAM (ưu tiên giảm dần):\n"
          "1. inval_write_req (invalidate)\n2. ecc_write_req (sửa ECC)\n3. lookup_req_ic0\n"
          "4. fill_req_ic0 (fill_grant_ic0)\n(inval_write_req từ Invalidation FSM,\necc_write_req từ gen_data_ecc_checking)", font=9, align="left")
    d.line([(296, 125), (330, 125), (330, 200)], "lookup_addr_ic0", label_at=(380, 140))
    d.line([(240, 270), (240, 300)])
    d.box("enc", 50, 440, 380, 60, "gen_ecc_wdata: prim_secded_inv_28_22_enc (tag)\n"
          "prim_secded_inv_39_32_enc × 2 (data)  [ICacheECC]", dashed=True, font=8)
    d.line([(240, 410), (240, 440)])
    d.box("tw", 50, 510, 380, 44, "gen_tweak_infection: XOR với địa chỉ/index [TweakInfection]",
          dashed=True, font=8)
    # RAMs (outside, in ibex_top)
    d.box("tag", 480, 330, 150, 70, "tag_bank × 2\n256 × TagSizeECC", "mem", font=9, dashed=False)
    d.box("dat", 480, 430, 150, 70, "data_bank × 2\n256 × LineSizeECC", "mem", font=9)
    d.text(None, 470, 300, 170, 26, "RAM ở ibex_top (ic_tag_* / ic_data_*)\nlatency đọc 1 chu kỳ", font=8)
    d.line([(430, 365), (480, 365)])
    d.line([(430, 470), (480, 470)])
    # ---------------- IC1 --------------------------------------------------------------
    d.frame("ic1", 680, 50, 400, 520, "IC1: tag compare / way select", font=11, kind="group")
    d.box("lv", 700, 90, 170, 60, "lookup_valid_ic1\nlookup_addr_ic1\nfill_in_ic1", "reg", font=9)
    d.line([(450, 110), (700, 110)], "lookup_actual_ic0 / lookup_addr_ic0 / fill_alloc_sel",
           label_at=(565, 98))
    d.box("tm", 700, 175, 170, 80, "tag_match_ic1[w] =\n(tag[21:0] ==\n{1'b1, addr[31:11]})\ntag_hit_ic1 = |match", font=8)
    d.line([(630, 365), (660, 365), (660, 210), (700, 210)], "tag_rdata_ic1", label_at=(650, 290))
    d.box("hm", 700, 270, 170, 60, "hit_data_ecc_ic1\n= OR (match[w] ? data[w])", font=9)
    d.line([(630, 470), (670, 470), (670, 300), (700, 300)], "", label_at=None)
    d.text(None, 674, 440, 80, 16, "ic_data_rdata", font=8, align="left")
    d.box("ws", 890, 270, 170, 80, "sel_way_ic1 =\n|tag_invalid ? lowest_invalid\n: round_robin_way_q",
          font=8)
    d.box("rr", 890, 370, 170, 40, "round_robin_way_q", "reg", font=9)
    d.line([(975, 370), (975, 350)])
    d.box("ec", 700, 360, 170, 110, "gen_data_ecc_checking\nprim_secded_inv_28_22_dec\n"
          "prim_secded_inv_39_32_dec\n→ ecc_err_ic1\n→ ecc_correction_*_q", dashed=True, font=8)
    d.line([(785, 330), (785, 360)])
    d.line([(870, 430), (1080, 430)], "")
    d.text(None, 960, 435, 120, 16, "ecc_error_o", font=8)
    # ---------------- Fill buffers ---------------------------------------------------------
    d.frame("fbf", 30, 600, 1050, 350, "Fill buffers (NUM_FB = 4), cấp phát theo thứ tự fb0 → fb3", font=11,
            kind="group")
    for i in range(4):
        d.box(f"fb{i}", 50 + i * 30, 640 + i * 12, 420, 200, "", "reg")
    d.box("fbt", 140, 676, 420, 200, "gen_fbs[fb]\nfill_busy_q, fill_stale_q, fill_cache_q, fill_hit_q\n"
          "fill_older_q[NUM_FB] (thứ tự tuổi)\nfill_addr_q, fill_way_q\n"
          "fill_ext_cnt_q / _hold_q / _done_q (request bus)\nfill_rvd_cnt_q (response)\n"
          "fill_out_cnt_q (đã cấp cho IF)\nfill_ram_done_q, fill_err_q[beat]\nfill_data_q (64 bit)", "reg",
          font=9)
    d.box("ea", 620, 640, 200, 70, "fill_ext_arb: buffer già nhất\ncó fill_ext_req\n→ fill_ext_req_addr",
          font=8)
    d.box("ra", 620, 730, 200, 60, "fill_ram_arb: ghi line\nđầy vào RAM (fill_ram_req)", font=8)
    d.box("oa", 620, 810, 200, 70, "fill_out_arb / fill_data_sel:\nbuffer già nhất chưa xuất\n→ fill_out_data",
          font=8)
    d.line([(560, 690), (620, 690)])
    d.line([(560, 760), (620, 760)])
    d.line([(560, 845), (620, 845)])
    d.line([(720, 730), (720, 720), (560, 720)], dashed=True)
    d.line([(820, 760), (850, 760), (850, 585), (445, 585), (445, 380), (430, 380)], "fill_req_ic0 / data / way",
           label_at=(600, 585))
    d.box("rq", 880, 630, 180, 80, "instr_req = (~en | branch)\n& lookup_grant | |fill_ext_req\n"
          "instr_addr = fill_ext ? ...\n: lookup_addr_ic0", font=8)
    d.line([(820, 670), (880, 670)])
    d.line([(1060, 670), (1110, 670), (1110, 30), (1300, 30)], "")
    d.text(None, 1305, 18, 240, 26, "instr_req_o, instr_addr_o\n← instr_gnt_i, instr_rvalid_i,"
           " instr_rdata_i, instr_err_i", font=8, align="left")
    d.line([(1290, 50), (1130, 50), (1130, 900), (560, 900), (560, 876)], "instr_rdata_i / rvalid / err",
           label_at=(900, 900))
    # ---------------- Output ------------------------------------------------------------
    d.frame("ob", 1150, 90, 380, 700, "Output / alignment", font=11, kind="group")
    d.box("ld", 1170, 130, 340, 60, "line_data = |fill_data_hit ? hit_data_ic1 : fill_out_data\n"
          "line_data_muxed = beat (output_addr_q[2] + skid_valid_q)", font=8)
    d.line([(870, 300), (880, 300), (880, 160), (1170, 160)], "hit_data_ic1", label_at=(1020, 160))
    d.line([(820, 860), (1142, 860), (1142, 180), (1170, 180)], "fill_out_data", label_at=(1000, 860))
    d.box("od", 1170, 220, 340, 50, "output_data = |fill_data_rvd ? instr_rdata_i\n: line_data_muxed",
          font=8)
    d.line([(1340, 190), (1340, 220)])
    d.box("sk", 1170, 300, 160, 70, "skid_data_q[15:0]\nskid_err_q\nskid_valid_q", "reg", font=9)
    d.box("oa2", 1350, 300, 160, 70, "output_addr_q[31:1]\n← branch ? addr_i\n: +2 / +4", "reg", font=8)
    d.line([(1250, 270), (1250, 300)])
    d.box("al", 1170, 400, 340, 110, "output_data_lo / _hi (chọn halfword theo addr[1])\n"
          "rdata_o = {hi, skid_valid_q ? skid_data_q : lo}\nvalid_o = skid_complete_instr |\n"
          "(data_valid & (~addr[1] | skid | err | compressed))\nerr_o, err_plus2_o", font=8)
    d.line([(1250, 370), (1250, 400)])
    d.line([(1430, 370), (1430, 400)])
    d.line([(1340, 510), (1340, 560)], "")
    d.text(None, 1170, 560, 340, 30, "valid_o, rdata_o[31:0], addr_o, err_o, err_plus2_o\n← ready_i",
           font=9, bold=True)
    # ---------------- Inval FSM ------------------------------------------------------------
    d.box("inv", 1170, 620, 340, 120, "Invalidation FSM (inval_state_q)\nOUT_OF_RESET → AWAIT_SCRAMBLE_KEY →\n"
          "INVAL_CACHE (inval_index_q 0..255) → INVAL_IDLE\n"
          "icache_inval_i → ic_scr_key_req_o\ninval_block_cache = (state != INVAL_IDLE)", "block", font=8)
    d.text(None, 1170, 750, 340, 30, "busy_o = inval_active | |(fill_busy_q & ~fill_rvd_done)",
           font=8)
    return d


def fig_cm_fsm():
    d = Diagram("Zcmp expansion FSM", 1160, 470)
    st = {"CmIdle": (460, 200), "CmPushStoreReg": (60, 60), "CmPushDecrSp": (60, 340),
          "CmPopLoadReg": (840, 40), "CmPopIncrSp": (840, 200), "CmPopZeroA0": (840, 360),
          "CmPopRetRa": (460, 380), "CmMvSecondReg": (460, 40)}
    for n, (x, y) in st.items():
        d.box(n, x, y, 200, 56, n, "init" if n == "CmIdle" else "state", shape="ellipse", font=10, bold=True)
    d.line([(460, 215), (200, 116)], "cm.push, rlist > 4", label_at=(300, 150))
    d.line([(160, 116), (160, 340)], "rlist_q == 4", label_at=(120, 230))
    d.line([(470, 248), (230, 342)], "cm.push, rlist == 4", label_at=(320, 268))
    d.line([(258, 362), (488, 256)], "", dashed=True)
    d.text(None, 320, 330, 150, 16, "id_in_ready (LAST)", font=9)
    d.line([(660, 215), (850, 82)], "cm.pop*, rlist > 4", label_at=(760, 135))
    d.line([(940, 96), (940, 200)], "rlist_q == 4", label_at=(990, 150))
    d.line([(660, 236), (840, 236)], "rlist == 4", label_at=(750, 250))
    d.line([(840, 220), (660, 220)], "", dashed=True)
    d.text(None, 680, 196, 150, 16, "cm.pop: LAST", font=9)
    d.line([(940, 256), (940, 360)], "cm.popretz", label_at=(990, 310))
    d.line([(860, 250), (640, 390)], "cm.popret", label_at=(735, 330))
    d.line([(840, 400), (660, 405)], "", label_at=None)
    d.line([(560, 380), (560, 256)], "LAST", dashed=True, label_at=(590, 320))
    d.line([(540, 200), (540, 96)], "cm.mvsa01 / cm.mva01s", label_at=(470, 150))
    d.line([(580, 96), (580, 200)], "LAST", dashed=True, label_at=(615, 150))
    d.text(None, 20, 430, 1120, 30, "Mọi chuyển trạng thái yêu cầu id_in_ready_i (từ CmIdle: valid_i & id_in_ready_i). "
           "flush_expanded_i (pc_set & PC_EXC) đưa cm_state_q về CmIdle. Nét đứt: quay về CmIdle.", font=9)
    return d
