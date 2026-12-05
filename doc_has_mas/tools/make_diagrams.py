#!/usr/bin/env python3
"""Generate all HAS/MAS diagrams as .drawio (editable) and .svg (preview) files."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from diagram_lib import Diagram  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "diagrams"


def top_level():
    d = Diagram("ibex_top block diagram", 1240, 760)
    d.box("f", 190, 30, 860, 700, "ibex_top", "frame", font=14, bold=True, valign="top")
    d.box("cg", 220, 80, 170, 60, "Core clock gate\nprim_clock_gating", "ctrl")
    d.box("core", 440, 80, 330, 290,
          "ibex_core\nIF / ID / EX / LSU / WB\nCSR, PMP, Controller\nCHERIoT EX (tùy chọn)",
          "core", font=13)
    d.box("rf", 440, 420, 330, 70,
          "Register file (FF / FPGA / Latch)\n+ ECC cho lockstep, thanh ghi capability",
          "mem")
    d.box("ic", 220, 410, 180, 90, "ICache RAMs\nTag RAM + Data RAM\nprim_ram_1p[_scr]", "mem")
    d.box("scr", 220, 540, 180, 70, "Scramble key / nonce\n(ICacheScramble)", "sec")
    d.box("ls", 440, 540, 330, 90,
          "ibex_lockstep (SecureIbex)\nShadow core trễ LockstepOffset chu kỳ\nso sánh output",
          "sec", dashed=True)
    d.box("ecc", 820, 90, 200, 80, "MemECC\nSECDED 39/32 encode/decode\n(intg 7 bit)", "sec")
    d.box("trvk", 820, 250, 200, 100,
          "ibex_trvk\nRevocation bitmap lookup\n(BaseIsaRV32IorCHERIoT)", "sec")
    d.box("al", 820, 540, 200, 70, "Alert OR\nminor / major_internal /\nmajor_bus", "ctrl")
    # internal edges
    d.line([(390, 110), (440, 110)], "clk_core")
    d.line([(605, 370), (605, 420)], "", both=True)
    d.text("t1", 610, 380, 110, 30, "rd/wr port A,B,W", font=10)
    d.line([(400, 455), (420, 455), (420, 300), (440, 300)], "", both=True)
    d.text("t2", 300, 375, 120, 30, "tag/data req/rsp", font=10)
    d.line([(310, 540), (310, 500)], "key")
    d.line([(770, 130), (820, 130)], "", both=True)
    d.line([(770, 300), (820, 300)], "data OBI", both=True)
    d.line([(605, 540), (605, 490)], "", dashed=True)
    d.line([(770, 585), (820, 585)], "")
    d.line([(700, 370), (700, 520), (920, 520), (920, 540)], "alert", dashed=False)
    # external left
    left = [(100, "clk_i, rst_ni"), (180, "test_en_i, scan_rst_ni"),
            (250, "fetch_enable_i (MuBi)\ncheriot_enable_i"), (320, "boot_addr_i, hart_id_i"),
            (390, "irq_software/timer/\nexternal/fast[14:0]/nm"), (460, "debug_req_i"),
            (575, "scramble_key/nonce_i\nscramble_key_valid_i")]
    for i, (y, lab) in enumerate(left):
        d.text(f"l{i}", 10, y - 18, 160, 36, lab, font=10, align="right")
        d.line([(172, y), (190, y)], "", arrow=False)
    d.line([(190, 100), (220, 100)], "")
    d.line([(190, 575), (220, 575)], "")
    d.line([(190, 250), (440, 250)], "")
    d.line([(190, 320), (440, 320)], "")
    d.line([(190, 180), (220, 180), (220, 140)], "", arrow=False)
    d.line([(190, 390), (205, 390), (205, 200), (440, 200)], "")
    d.line([(190, 460), (210, 460), (210, 230), (440, 230)], "")
    # external right
    right = [(130, "instr_* (OBI)\n+ rdata_intg"), (300, "data_* (OBI)\n+ tag, intg"),
             (330, "trvk_revbm_* (OBI)"), (575, "alert_minor_o\nalert_major_*_o"),
             (660, "*_shadow_o\nlockstep_cmp_en_o"), (700, "core_sleep_o, crash_dump_o\n"
                                                          "double_fault_seen_o")]
    for i, (y, lab) in enumerate(right):
        d.text(f"r{i}", 1070, y - 18, 165, 36, lab, font=10, align="left")
    d.line([(1020, 130), (1065, 130)], "", both=True)
    d.line([(1020, 290), (1065, 290)], "", both=True)
    d.line([(1020, 330), (1065, 330)], "", both=True)
    d.line([(1020, 575), (1065, 575)], "")
    d.line([(770, 600), (790, 600), (790, 660), (1065, 660)], "")
    d.line([(305, 80), (305, 60), (1040, 60), (1040, 700), (1065, 700)], "", dashed=True)
    return d


def core_pipeline():
    d = Diagram("ibex_core pipeline", 1320, 720)
    cols = [(30, "IF stage (ibex_if_stage)", "core"), (350, "ID stage (ibex_id_stage)", "core"),
            (670, "EX block (ibex_ex_block)", "core"), (990, "LSU + WB stage", "core")]
    for x, lab, k in cols:
        d.box("c" + str(x), x, 30, 300, 470, lab, "frame", font=13, bold=True, valign="top")
    # IF
    d.box("pb", 50, 70, 260, 70, "Prefetch buffer / ICache\n(ibex_prefetch_buffer | ibex_icache)",
          "mem")
    d.box("ff", 50, 165, 260, 55, "Fetch FIFO (ibex_fetch_fifo)\nNUM_REQS = 2", "mem")
    d.box("cd", 50, 245, 260, 60, "Compressed decoder\nRV32C/Zca/Zcb/Zcmp → 32-bit", "core")
    d.box("di", 50, 330, 260, 50, "Dummy instr. insertion\n(SecureIbex)", "sec", dashed=True)
    d.box("bp", 50, 400, 260, 45, "Branch predictor (tùy chọn)", "core", dashed=True)
    d.box("pc", 50, 455, 260, 35, "PC mux: BOOT/JUMP/EXC/ERET/DRET/BP", "ctrl", font=10)
    # ID
    d.box("dec", 370, 70, 260, 70, "Decoder (ibex_decoder)\nALU/MD/CSR/LSU/CHERIoT ctrl", "core")
    d.box("ctl", 370, 165, 260, 80, "Controller (ibex_controller)\nFSM, exception, IRQ, debug,\n"
          "stall / flush", "ctrl")
    d.box("opm", 370, 270, 260, 60, "Operand mux + immediate\nforwarding WB→ID", "core")
    d.box("rfp", 370, 355, 260, 55, "Register file read\nrs1 / rs2 (+ capability)", "mem")
    d.box("idr", 370, 430, 260, 55, "ID/EX: ID stage là thanh ghi\npipeline duy nhất trước EX",
          "ext", font=10)
    # EX
    d.box("alu", 690, 70, 260, 75, "ALU (ibex_alu)\nadd/shift/logic/compare\n+ RV32B (tùy chọn)",
          "core")
    d.box("md", 690, 170, 260, 70, "MultDiv\nfast | slow | single-cycle", "core")
    d.box("bt", 690, 265, 260, 50, "Branch target ALU (tùy chọn)", "core", dashed=True)
    d.box("cx", 690, 340, 260, 90, "ibex_cheriot_ex\ncapability check, set bounds,\n"
          "seal/unseal, PCC update", "sec")
    # LSU / WB
    d.box("lsu", 1010, 70, 260, 110, "Load-Store Unit\n(ibex_load_store_unit)\nmisaligned split,"
          "\ncapability 2-word access", "mem")
    d.box("pmp", 1010, 205, 260, 60, "PMP check (ibex_pmp)\nchannel I, I2, D", "sec")
    d.box("wb", 1010, 290, 260, 80, "WB stage (ibex_wb_stage)\nWritebackStage=1: 3-stage\n"
          "WritebackStage=0: bypass", "core")
    d.box("rfw", 1010, 395, 260, 55, "Register file write port", "mem")
    # bottom
    d.box("csr", 350, 540, 620, 70, "CSR (ibex_cs_registers) - truy cập từ ID/EX/WB: M-mode CSR, PMP CSR, counters, "
          "debug CSR,\nCHERIoT SCR (MEPCC, MTCC, MTDC, MSCRATCHC, ZTOPC, ...)", "ctrl")
    d.text("bus1", 30, 640, 300, 40, "instr_req/gnt/rvalid/addr/rdata/err", font=10)
    d.text("bus2", 990, 640, 300, 40, "data_req/gnt/rvalid/we/be/addr/wdata/rdata/err/tag",
           font=10)
    # edges
    d.line([(180, 140), (180, 165)])
    d.line([(180, 220), (180, 245)])
    d.line([(180, 305), (180, 330)])
    d.line([(310, 355), (330, 355), (330, 105), (370, 105)], "instr_rdata_id")
    d.line([(500, 140), (500, 165)])
    d.line([(500, 245), (500, 270)])
    d.line([(630, 300), (690, 300), (690, 107)], "", arrow=False)
    d.line([(650, 300), (650, 205), (690, 205)])
    d.line([(650, 300), (650, 385), (690, 385)])
    d.line([(950, 107), (1010, 107)], "addr (adder)")
    d.line([(1140, 180), (1140, 205)])
    d.line([(950, 205), (980, 205), (980, 330), (1010, 330)], "result")
    d.line([(1140, 370), (1140, 395)])
    d.line([(1010, 420), (650, 420), (650, 330), (630, 330)], "fwd", dashed=True,
           label_at=(820, 420))
    d.line([(370, 205), (330, 205), (330, 472), (310, 472)], "pc_set / pc_mux",
           label_at=(330, 520))
    d.line([(180, 70), (180, 20), (10, 20), (10, 660), (30, 660)], "", both=True)
    d.line([(1270, 125), (1300, 125), (1300, 660), (1290, 660)], "", both=True)
    return d


def controller_fsm():
    d = Diagram("ibex_controller FSM", 1100, 600)
    S = {"RESET": (60, 40), "DBG_TAKEN_IF": (420, 40), "SLEEP": (900, 40),
         "BOOT_SET": (60, 240), "FIRST_FETCH": (330, 240), "DECODE": (620, 240),
         "WAIT_SLEEP": (900, 240), "IRQ_TAKEN": (330, 460), "FLUSH": (620, 460),
         "DBG_TAKEN_ID": (900, 460)}
    for k, (x, y) in S.items():
        d.box(k, x, y, 150, 56, k, "init" if k == "RESET" else "state", shape="ellipse",
              font=11, bold=True)
    L = d.line
    L([(135, 96), (135, 240)], "rst_ni = 1")
    L([(210, 268), (330, 268)])
    L([(480, 262), (620, 262)], "id_in_ready")
    L([(380, 296), (380, 460)], "handle_irq", label_at=(380, 380))
    L([(370, 240), (370, 160), (470, 160), (470, 96)], "enter_debug_mode", label_at=(420, 160))
    L([(640, 290), (640, 470), (480, 470)], "handle_irq & !stall", label_at=(560, 440))
    L([(480, 505), (560, 505), (560, 285), (620, 285)], "mtvec", label_at=(560, 350))
    L([(720, 296), (720, 460)], "special_req\n(exc, mret, wfi,\nfence.i, csr)",
      label_at=(720, 380))
    L([(680, 460), (680, 296)], "done", label_at=(680, 330))
    L([(770, 500), (900, 500)], "ebreak/debug", label_at=(835, 520))
    L([(975, 460), (975, 410), (750, 410), (750, 296)], "", label_at=(860, 410))
    L([(770, 475), (860, 475), (860, 268), (900, 268)], "wfi", label_at=(860, 340))
    L([(975, 240), (975, 96)])
    L([(900, 75), (600, 75), (600, 200), (450, 200), (450, 240)], "irq / nmi / debug_req",
      label_at=(750, 75))
    L([(680, 240), (680, 55), (570, 55)], "enter_debug_mode", label_at=(680, 140))
    L([(570, 85), (650, 85), (650, 240)])
    d.text("n", 20, 545, 1060, 50,
           "DECODE: trạng thái hoạt động bình thường. FLUSH: xử lý exception, MRET/DRET, WFI, "
           "FENCE.I, CSR side-effect. IRQ_TAKEN: ghi mepc/mcause, nhảy tới mtvec. "
           "DBG_TAKEN_IF/ID: vào debug mode (ghi dpc, dcsr).", font=11, align="left")
    return d


def lsu_fsm():
    d = Diagram("LSU FSM", 1100, 560)
    S = {"IDLE": (470, 40), "WAIT_GNT_MIS": (80, 200), "WAIT_RVALID_MIS": (80, 400),
         "WAIT_RVALID_MIS_\nGNTS_DONE": (380, 400), "WAIT_GNT": (470, 220),
         "CTX_WAIT_GNT1": (760, 200), "CTX_WAIT_GNT2": (760, 330), "CTX_WAIT_RESP": (760, 460)}
    W, H = 180, 56
    for k, (x, y) in S.items():
        d.box(k.replace("\n", ""), x, y, W, H, k, "init" if k == "IDLE" else "state",
              shape="ellipse", font=10, bold=True)

    def p(k, side, off=0):
        x, y = S[k]
        return {"l": (x, y + H / 2 + off), "r": (x + W, y + H / 2 + off),
                "t": (x + W / 2 + off, y), "b": (x + W / 2 + off, y + H)}[side]
    d.line([p("IDLE", "l"), (170, 68), p("WAIT_GNT_MIS", "t")], "req & misaligned & !gnt",
           label_at=(260, 68))
    d.line([p("IDLE", "b", -60), (500, 160), (170, 160), (170, 200)], "", arrow=False)
    d.line([(170, 160), (130, 160), (130, 400)], "misaligned & gnt", label_at=(90, 330))
    d.line([p("WAIT_GNT_MIS", "b"), p("WAIT_RVALID_MIS", "t")], "gnt")
    d.line([p("IDLE", "b", 10), p("WAIT_GNT", "t", 10)], "req & !gnt")
    d.line([p("WAIT_GNT", "t", -20), p("IDLE", "b", -20)], "gnt", label_at=(530, 150))
    d.line([p("WAIT_RVALID_MIS", "r"), p("WAIT_RVALID_MIS_\nGNTS_DONE", "l")],
           "rvalid & gnt(2nd)")
    d.line([p("WAIT_RVALID_MIS", "r", -15), (330, 300), p("WAIT_GNT", "l")],
           "rvalid & !gnt", label_at=(330, 300))
    d.line([p("WAIT_RVALID_MIS_\nGNTS_DONE", "r"), (640, 428), (640, 96), (650, 96)], "",
           arrow=False)
    d.line([(640, 96), p("IDLE", "r")[0:1] + (80,)], "rvalid", label_at=(640, 330))
    d.line([p("IDLE", "r"), (850, 68), p("CTX_WAIT_GNT1", "t")], "cap access & !gnt",
           label_at=(780, 50))
    d.line([p("CTX_WAIT_GNT1", "b"), p("CTX_WAIT_GNT2", "t")], "gnt (word 0)")
    d.line([p("CTX_WAIT_GNT2", "b"), p("CTX_WAIT_RESP", "t")], "gnt & !rvalid")
    d.line([p("CTX_WAIT_GNT2", "r"), (1020, 358), (1020, 60), (650, 60)], "gnt & rvalid",
           label_at=(1020, 250))
    d.line([p("CTX_WAIT_RESP", "r"), (1050, 488), (1050, 50), (650, 50)], "rvalid",
           label_at=(1050, 420))
    d.text("n", 20, 520, 1060, 30, "CTX_*: truy cập capability 64 bit (2 word) khi CHERIoT bật. "
           "Mũi tên về IDLE còn kích hoạt khi có lỗi PMP/CHERIoT.", font=11, align="left")
    return d


def multdiv_fsm():
    d = Diagram("MultDiv FSM", 1100, 260)
    names = ["MD_IDLE", "MD_ABS_A", "MD_ABS_B", "MD_COMP", "MD_LAST", "MD_CHANGE_SIGN",
             "MD_FINISH"]
    for i, n in enumerate(names):
        d.box(n, 20 + i * 155, 90, 130, 56, n, "init" if i == 0 else "state", shape="ellipse",
              font=10, bold=True)
    for i in range(len(names) - 1):
        d.line([(150 + i * 155, 118), (175 + i * 155, 118)])
    d.line([(1015, 146), (1015, 200), (85, 200), (85, 146)], "kết thúc → MD_IDLE",
           label_at=(550, 200))
    d.line([(85, 90), (85, 40), (480, 40), (480, 90)], "MUL (slow): đi thẳng MD_COMP",
           label_at=(280, 40), dashed=True)
    d.text("n", 20, 225, 1060, 30, "DIV/REM: lấy trị tuyệt đối toán hạng (ABS_A/ABS_B), "
           "lặp 32 chu kỳ ở MD_COMP, sửa dấu ở MD_CHANGE_SIGN.", font=11, align="left")
    return d


def icache_inval_fsm():
    d = Diagram("ICache invalidation FSM", 1000, 220)
    names = [("OUT_OF_RESET", 40), ("AWAIT_SCRAMBLE_KEY", 260), ("INVAL_CACHE", 520),
             ("INVAL_IDLE", 780)]
    for n, x in names:
        d.box(n, x, 70, 180, 56, n, "init" if x == 40 else "state", shape="ellipse", font=10,
              bold=True)
    d.line([(220, 98), (260, 98)], "")
    d.line([(440, 98), (520, 98)], "key valid")
    d.line([(700, 98), (780, 98)], "index = max")
    d.line([(870, 126), (870, 180), (610, 180), (610, 126)], "icache_inval_i (FENCE.I)",
           label_at=(740, 180))
    d.line([(130, 70), (130, 30), (610, 30), (610, 70)], "!ICacheScramble", dashed=True,
           label_at=(370, 30))
    return d


def obi_wave():
    d = Diagram("OBI transaction timing", 1000, 330)
    x0, cw, n = 130, 95, 9
    sig = ["clk", "req", "gnt", "addr", "we", "rvalid", "rdata/err"]
    for i, s in enumerate(sig):
        d.text("s" + s, 10, 40 + i * 40, 110, 24, s, font=11, bold=True, align="right")
    # clock
    pts = []
    for k in range(n):
        x = x0 + k * cw
        pts += [(x, 64), (x, 44), (x + cw / 2, 44), (x + cw / 2, 64)]
    pts.append((x0 + n * cw, 64))
    d.line(pts, arrow=False, width=1)
    for k in range(n):
        d.text(f"c{k}", x0 + k * cw, 20, cw, 18, f"C{k}", font=9)

    def digital(row, highs):
        y_hi, y_lo = 80 + row * 40, 100 + row * 40
        p, cur = [(x0, y_lo)], y_lo
        for k in range(n):
            v = y_hi if k in highs else y_lo
            x = x0 + k * cw
            if v != cur:
                p += [(x, cur), (x, v)]
                cur = v
        p.append((x0 + n * cw, cur))
        d.line(p, arrow=False, width=1.4, color="#1f4e9a")

    def bus(row, segs):
        y1, y2 = 80 + row * 40, 100 + row * 40
        for a, b, lab in segs:
            xa, xb = x0 + a * cw, x0 + b * cw
            d.line([(xa, (y1 + y2) / 2), (xa + 6, y1), (xb - 6, y1), (xb, (y1 + y2) / 2),
                    (xb - 6, y2), (xa + 6, y2), (xa, (y1 + y2) / 2)], arrow=False,
                   color="#1f4e9a")
            d.text(f"b{row}{a}", xa, y1, xb - xa, y2 - y1, lab, font=10)
    digital(0, {1, 2, 4})
    digital(1, {2, 4})
    bus(2, [(1, 3, "A0"), (4, 5, "A1")])
    bus(3, [(1, 3, "0 (read)"), (4, 5, "1 (write)")])
    digital(4, {4, 6})
    bus(5, [(4, 5, "D0"), (6, 7, "err=0")])
    d.text("n", 20, 300, 960, 24, "C1: request chưa được grant (wait state). C2: gnt → "
           "address phase hoàn tất. C4: response cho A0 và grant cho A1 cùng chu kỳ "
           "(pipelined).", font=10, align="left")
    return d


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for fn in (top_level, core_pipeline, controller_fsm, lsu_fsm, multdiv_fsm,
               icache_inval_fsm, obi_wave):
        d = fn()
        (OUT / f"{fn.__name__}.drawio").write_text(d.to_drawio(), encoding="utf-8")
        (OUT / f"{fn.__name__}.svg").write_text(d.to_svg(), encoding="utf-8")
        print("wrote", fn.__name__)


if __name__ == "__main__":
    main()
