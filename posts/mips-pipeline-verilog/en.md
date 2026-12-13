We implemented a 32-bit MIPS processor in Verilog HDL (IEEE 1364-2005) in the open-source [`mips-cpu-verilog`](https://github.com/josedercysilva/mips-cpu-verilog) repository alongside [Vinicius Menezes](https://github.com/vs0808), featuring a 5-stage pipeline (`IF`, `ID`, `EX`, `MEM`, `WB`), 16 instructions, and physical prototyping on the Terasic DE10-Lite board (Intel MAX 10 FPGA). To measure the real cost of each microarchitectural decision, we synthesized and compared three variants on the same silicon: **Single-Cycle** (baseline), a **Pipeline without hazard control**, and a **Full-Hazard Pipeline**.

The benchmarks revealed two counter-intuitive results:

1. The variant without hazard control reached the highest FPGA clock (**64.34 MHz**), yet executed *Bubble Sort* up to **1.82× slower** in wall-clock time than the full pipeline (**58.25 MHz**) due to `nop` insertion.
2. Even with hardware forwarding and *Load-Use* detection, the pipeline beat Single-Cycle on *Bubble Sort* (`1.022×`), but **lost to Single-Cycle on recursive code (`fib(7)`, `0.882×`)**.

---

## 1. Architecture of the 5-Stage Core

The processor adopts a Harvard architecture (separate 256-word × 32-bit instruction ROM and data RAM) and supports exactly **16 instructions**: `add`, `sub`, `and`, `or`, `slt`, `nor`, `sll`, `jr`, `lw`, `sw`, `addi`, `slti`, `beq`, `bne`, `j`, and `jal`.

This instruction set was chosen as the minimal subset needed to execute the classic `sort`/`swap` routine (termed *Bubble Sort* in Patterson & Hennessy, Ch. 2, though structurally an adjacent-swap *Insertion Sort*), compiled into [`assembly-mips/sort.s`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/assembly-mips/sort.s) with subroutine calls, stack frame management (`$sp`), and word indexing (`sll`):

```c
void sort(int v[], int n) {
    int i, j;
    for (i = 0; i < n; i += 1) {
        for (j = i - 1; j >= 0 && v[j] > v[j + 1]; j -= 1) {
            swap(v, j);
        }
    }
}

void swap(int v[], int k) {
    int temp;
    temp = v[k];
    v[k] = v[k + 1];
    v[k + 1] = temp;
}
```

The core in [`src/`](https://github.com/josedercysilva/mips-cpu-verilog/tree/main/src) consists of **20 parameterized modules** (`DATA_WIDTH`, `ADDR_WIDTH`, `MEM_DEPTH`, `REG_ADDR_WIDTH`) organized across `datapath/`, `control/`, `memory/`, `pipeline/`, `hazard/`, and integrated in [`src/mips_pipeline_top.v`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/src/mips_pipeline_top.v). The [`ARCHITECTURE.md`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/ARCHITECTURE.md) guide documents the full 20-module inventory, stage-by-stage walkthrough, and complete control truth table for all 16 instructions.

![Full datapath of the 5-stage pipelined MIPS with hazard control](img/en/mips_pipeline_architecture.svg)

---

## 2. Where Textbook Theory Becomes an RTL Problem

In textbook diagrams, *forwarding*, *stalls*, and *flushes* appear as isolated boxes. In Verilog practice, bugs emerge at the corner cases between stages. Below are the four decisions that define the behavior of `src/`.

### `EX/MEM > MEM/WB` Priority and `$zero` Protection

In [`src/hazard/forwarding_unit.v`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/src/hazard/forwarding_unit.v), if two consecutive instructions write to the same register before a third reads it, the newest value sits in `EX/MEM` and must take priority over `MEM/WB`. Furthermore, `$zero` (`$0`) must never be forwarded:

```verilog
// Forwarding for operand A (rs)
if (ex_mem_reg_write && (ex_mem_write_reg != {REG_ADDR_WIDTH{1'b0}}) && (ex_mem_write_reg == id_ex_rs))
    forward_a = 2'b10;
else if (mem_wb_reg_write && (mem_wb_write_reg != {REG_ADDR_WIDTH{1'b0}}) && (mem_wb_write_reg == id_ex_rs))
    forward_a = 2'b01;
else
    forward_a = 2'b00;
```

### `jal -> jr $ra` Forwarding, `WB -> ID` Bypass, and `jr` Gating

Three details in [`src/mips_pipeline_top.v`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/src/mips_pipeline_top.v) prevent silent failures during subroutine calls:

1. **Immediate return after `jal`:** when `jal` is in `EX/MEM` (`mem_mem_to_reg == 2'b10`), the result has not passed through the ALU — the valid value is `mem_pc_plus_4`:
   ```verilog
   wire [DATA_WIDTH-1:0] mem_forward_data = (mem_mem_to_reg == 2'b10) ? mem_pc_plus_4 : mem_alu_result;
   ```
2. **Write-through `WB -> ID` outside `reg_file.v`:** two multiplexers in the `ID` stage of `mips_pipeline_top.v` forward `wb_write_data` directly to `id_read_data1/2` on the same clock cycle as the write. Keeping this outside `reg_file.v` allowed reusing the exact same register file in the no-hazard pipeline variant.
3. **Clearing `reg_write` for `jr`:** in [`main_control.v`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/src/control/main_control.v), R-type instructions assert `reg_write = 1`. The top-level explicitly clears this signal when `id_is_jr` is true (`id_reg_write = id_reg_write_raw & ~id_is_jr`), preventing false triggers in `forwarding_unit`.

### Latch-Free *Load-Use* Detection

When an instruction in `ID` depends on an `lw` currently in `EX`, forwarding cannot resolve the dependency in time because the data only exits RAM in `MEM`. [`src/hazard/hazard_detection_unit.v`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/src/hazard/hazard_detection_unit.v) freezes `PC` and `IF/ID` for 1 cycle and injects zeroed control signals into `ID/EX`:

```verilog
always @(*) begin
    if (id_ex_mem_read && (id_ex_rt != {REG_ADDR_WIDTH{1'b0}}) &&
        ((id_ex_rt == if_id_rs) || (id_ex_rt == if_id_rt))) begin
        pc_write        = 1'b0;
        if_id_write     = 1'b0;
        control_mux_sel = 1'b1;
    end else begin
        pc_write        = 1'b1;
        if_id_write     = 1'b1;
        control_mux_sel = 1'b0;
    end
end
```

### Synchronous Flushes and `next_pc` Priority

Unconditional jumps (`j`, `jal`) resolve in the `ID` stage (`1` bubble via `if_id_flush`), while conditional branches (`beq`, `bne`) and `jr` resolve in `EX` (`2` bubbles via `if_id_flush` and `id_ex_flush`). Because an instruction in `EX` is always older than one in `ID`, `ex_branch_taken` and `ex_jr` take priority over `id_jump_taken` when selecting `next_pc`:

```verilog
assign if_id_flush = ex_branch_taken | ex_jr | id_jump_taken;
assign id_ex_flush = ex_branch_taken | ex_jr;

always @(*) begin
    if (ex_branch_taken)      next_pc = ex_branch_target;
    else if (ex_jr)           next_pc = ex_forward_a_data;
    else if (id_jump_taken)   next_pc = id_pc_jump;
    else                      next_pc = if_pc_plus_4;
end
```

---

## 3. MAX 10 FPGA Synthesis and the 64.34 MHz Paradox

The three isolated cores were synthesized in Intel Quartus Prime 19.1 targeting the **Intel MAX 10 (`10M50DAF484C7G`)** FPGA under a 50.00 MHz clock constraint (*Slow 1200mV 85C* timing model):

| Metric | Single-Cycle ([`monociclo/`](https://github.com/josedercysilva/mips-cpu-verilog/tree/main/monociclo)) | Pipeline No Hazards ([`pipeline_sem_hazard/`](https://github.com/josedercysilva/mips-cpu-verilog/tree/main/pipeline_sem_hazard)) | Pipeline w/ Hazards ([`src/`](https://github.com/josedercysilva/mips-cpu-verilog/tree/main/src)) |
| :--- | :---: | :---: | :---: |
| **Logic Elements (LEs)** | `13,093 / 49,760` (`26%`) | `12,190 / 49,760` (`24%`) | `12,424 / 49,760` (`25%`) |
| **Combinational LUTs** | `7,926` (`16%`) | `8,020` (`16%`) | `8,312` (`17%`) |
| **Dedicated Registers** | `9,217` (`19%`) | `9,611` (`19%`) | `9,614` (`19%`) |
| **Fmax (Slow 1200mV 85C)** | `45.31 MHz` (`22.07 ns`) | `64.34 MHz` (`15.54 ns`) | **58.25 MHz** (`17.17 ns`) |
| **Setup Slack (`clk` @ 50 MHz)** | `-2.070 ns` *(fails)* | `+4.457 ns` *(passes)* | **+2.833 ns** *(passes)* |

> **Note:** *Pipeline No Hazards* refers to the pipeline **without hardware hazard control** ([`pipeline_sem_hazard/`](https://github.com/josedercysilva/mips-cpu-verilog/tree/main/pipeline_sem_hazard)); *Pipeline w/ Hazards* refers to the pipeline **with hardware hazard control** ([`src/`](https://github.com/josedercysilva/mips-cpu-verilog/tree/main/src)).

![Maximum frequency of the three architectures against the 50 MHz DE10-Lite oscillator](img/en/fpga_max10_fmax.svg)

Adding full hazard control cost only **+234 LEs (+1.9%)** over the no-hazard pipeline, keeping Fmax at **58.25 MHz** (above the board's native 50 MHz oscillator, where Single-Cycle fails timing). Because the `256 × 32-bit` data RAM uses combinational reads, Quartus infers it in flip-flops and LUT multiplexers (rather than synchronous M9K BRAM blocks), which accounts for the `~9,200–9,600` dedicated registers and keeps the `MEM` stage heavy on the critical path.

When running `sort.bin` (up to RAM sorting completion), the higher-clock paradox emerges:

| Architecture / Firmware | Status | Static Instr. (`nop`s) | Cycles | CPI | Real Time (Fmax) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Pipeline No Hazards** — Original (`sort.bin`) | FAIL | `49` (`8`) | *timeout* | — | Corrupts data / flow |
| **Pipeline No Hazards** — Bubbles (`sort_nops.bin`) | PASS | `97` (`56`) | `392` | `2.53` | `6,092.6 ns` (`1.82×` slower) |
| **Pipeline No Hazards** — Reordered (`sort_reordenado.bin`) | PASS | `84` (`43`) | `361` | `2.33` | `5,610.8 ns` (`1.68×` slower) |
| **Single-Cycle** (`sort.bin`) | PASS | `49` (`8`) | `155` | `1.00` | `3,420.8 ns` |
| **Pipeline w/ Hazards** (`sort.bin`) | **PASS** | `49` (`8`) | **195** | **1.26** | **3,348.2 ns** |

![Real execution time of sort.bin at Fmax across the four working configurations](img/en/sort_execution_time.svg)

Without hazard hardware, the original program fails. Mitigating hazards in software via [`montar_sem_hazard.py`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/pipeline_sem_hazard/montar_sem_hazard.py) with mechanical `nop`s or instruction reordering pushes CPI (computed over the `155` useful dynamic instructions executed in the original *Bubble Sort* loop) to `2.33–2.53`, causing the **64.34 MHz** core to take **5,610.8–6,092.6 ns** — well behind the hardware-controlled pipeline (**3,348.2 ns**).

---

## 4. When the Pipeline Loses to Single-Cycle

Comparing Single-Cycle (`Tmin = 22.07 ns`) and the Full-Hazard Pipeline (`Tmin = 17.17 ns`) across three distinct firmwares:

| Firmware ([`assembly-mips/`](https://github.com/josedercysilva/mips-cpu-verilog/tree/main/assembly-mips)) | Single-Cycle (cycles / time) | Pipeline (cycles / time) | CPI / IPC | Speedup (Fmax) | Waste (`stalls` + `flushes`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `sort.bin` *(sorted RAM)* | `155` / `3,420.8 ns` | `195` / `3,348.2 ns` | `1.26` / `0.79` | **1.022×** | `39` slots (`20.0%`) |
| `sort.bin` *(end `jr $ra -> 0`)* | `187` / `4,127.1 ns` | `238` / `4,086.5 ns` | `1.27` / `0.79` | **1.010×** | `51` slots (`21.4%`) |
| `teste_isa.bin` *(16 instr.)* | `40` / `882.8 ns` | `50` / `858.5 ns` | `1.25` / `0.80` | **1.028×** | `9` slots (`18.0%`) |
| `teste_hazards.bin` *(`fib(7)`)* | `495` / `10,924.6 ns` | `721` / `12,379.6 ns` | `1.46` / `0.69` | **0.882×** | `225` slots (`31.2%`) |

![Pipeline cycle anatomy: useful cycles versus stalls and control flushes](img/en/pipeline_cycle_anatomy.svg)

The math is straightforward: since the pipeline's maximum frequency gain over Single-Cycle is `58.25 / 45.31 = 1.29×`, the pipeline only wins in wall-clock time when **CPI < 1.29**.

On `sort.bin` and `teste_isa.bin`, CPI stays between `1.25` and `1.27` and the pipeline wins. On [`teste_hazards.bin`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/assembly-mips/teste_hazards.s) (which runs double recursion `fib(7)`, with a MARS 4.5 reference mirror in [`assembly-mips/mars/`](https://github.com/josedercysilva/mips-cpu-verilog/tree/main/assembly-mips/mars)), the high density of branches and calls (`beq`, `bne`, `jal`, `jr`) triggers `66` EX flushes (×2 cycles) and `49` ID flushes (×1 cycle). Waste climbs to **31.2%**, CPI rises to **1.46**, and Single-Cycle finishes in `10,924.6 ns` against `12,379.6 ns` for the Pipeline. The main bottleneck is not data *stalls*, but **control flushes**.

---

## 5. Physical Prototyping on the Terasic DE10-Lite

To validate the processor in silicon without modifying the core in `src/`, we built an additive SoC layer in [`fpga/`](https://github.com/josedercysilva/mips-cpu-verilog/tree/main/fpga) (with the full 71-pin mapping documented in [`fpga/README.md`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/fpga/README.md)):

![Architecture of the pipelined MIPS SoC deployed on the Terasic DE10-Lite](img/en/de10_lite_soc_architecture.svg)

- [`fpga/mips_pipeline_soc.v`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/fpga/mips_pipeline_soc.v) adds memory-mapped I/O reads (MMIO at addresses `0x3E0..0x3F4`) in the `MEM` stage so [`sort_fpga_soc.s`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/fpga/sort_fpga_soc.s) can read the initial array.
- [`fpga/lfsr_vec_gen.v`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/fpga/lfsr_vec_gen.v) provides the fixed array `9 5 8 2 7 1` (`SW[3] = 0`) or draws 6 digits `0..9` via a 32-bit LFSR @ 50 MHz (`SW[3] = 1`).
- [`fpga/de10_lite_top.v`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/fpga/de10_lite_top.v) implements *Power-On Reset*, 2-FF synchronization and *debounce* (≈20 ms) for `KEY[1:0]`/`SW[9:0]`, a four-mode clock divider (manual step on `KEY[1]`, `~2.98 Hz`, `~23.84 Hz`, and `25 MHz`), 6-digit mirroring on `HEX5..HEX0` (with the decimal point `DP` lighting for 4 cycles on each `swap` write), a BCD cycle counter (`SW[9] = 1`), and telemetry for `done`, `dmem_we`, `stall`, `flush`, `run`, and `pc[6:2]` on `LEDR[9:0]`.

Full synthesis with **71/71 official pins** closed at **13,083 LEs (26%)**, **9,920 registers (20%)**, **Fmax = 40.72 MHz** on `cpu_clk` (`136.80 MHz` on `MAX10_CLK1_50`), and **TNS = 0.000 ns**, sorting `9 5 8 2 7 1` → `1 2 5 7 8 9` in **431 cycles** on the physical board.

<figure class="prose-figure">
  <video controls muted playsinline preload="metadata" poster="img/de10_lite_antes_ordenar.jpg">
    <source src="img/de10_lite_sort.mp4" type="video/mp4">
  </video>
  <figcaption>Live Bubble Sort execution on the Terasic DE10-Lite: 9 5 8 2 7 1 → 1 2 5 7 8 9 in 431 cycles (1.10×, muted).</figcaption>
</figure>

![Terasic DE10-Lite board before sorting, displaying the initial array 9 5 8 2 7 1 on HEX5..HEX0](img/de10_lite_antes_ordenar.jpg)

![Terasic DE10-Lite board after sorting, displaying 1 2 5 7 8 9 with LEDR9 (done) lit](img/de10_lite_depois_ordenar.jpg)

If you do not have the physical board, you can [open the interactive DE10-Lite simulator right in the browser](simulador/simulador_de10_lite.html) — it replays `HEX5..HEX0`, `LEDR[9:0]` (`stall`, `flush`, `done`, `pc`), and the BCD counter cycle by cycle from the real RTL trace. To generate new traces or test custom arrays (`VEC="9 8 6 4 2 0"`, `preset-lfsr`), [`simulacao/`](https://github.com/josedercysilva/mips-cpu-verilog/tree/main/simulacao) runs **100% the exact same DE10-Lite RTL and firmware** (`de10_lite_top.v` + `sort_fpga_soc.bin`) using only `iverilog` and the Python 3 standard library (no `.venv`).

---

## 6. Verification and Reproducibility

- **RTL and FPGA regression (`make test-all`):** 14 unit/integration testbenches in [`tb/`](https://github.com/josedercysilva/mips-cpu-verilog/tree/main/tb) (0 warnings under `iverilog -g2012 -Wall`) + 4 MMIO SoC runs + 5 DE10-Lite physical wrapper scenarios.
- **Formal SVA verification ([`formal_test/`](https://github.com/josedercysilva/mips-cpu-verilog/tree/main/formal_test)):** proven via **Yosys / MiniSat (SAT solver)** in [`formal_forwarding_unit.sv`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/formal_test/formal_forwarding_unit.sv) (5 properties: `$zero` protection, `EX/MEM > MEM/WB` priority, `reg_write` dependency, mutual exclusion, and no `2'b11`) and [`formal_top_control.sv`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/formal_test/formal_top_control.sv) (5 bus and control invariants).
- **Living documentation:** [`README.md`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/README.md) summarizes usage commands, [`ARCHITECTURE.md`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/ARCHITECTURE.md) details all 20 modules, and [`AGENTS.md`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/AGENTS.md) defines the repository's build and test invariants.

```bash
make test-all                     # Full regression (14/14 core + FPGA suite)
make benchmark                    # Single-Cycle vs. Pipeline comparison
make -C pipeline_sem_hazard run   # Simulates original, sort_nops, and sort_reordenado
make sim-web                      # Opens the visual DE10-Lite simulator in the browser
make fpga-build && make fpga-pgm  # Quartus synthesis (71 pins) and DE10-Lite programming
```

### References and Links

1. **Full repository (MIT):** [`josedercysilva/mips-cpu-verilog`](https://github.com/josedercysilva/mips-cpu-verilog)
2. **Technical architecture guide and 16-instruction truth table:** [`ARCHITECTURE.md`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/ARCHITECTURE.md)
3. **DE10-Lite visual simulator:** [open live in the browser](simulador/simulador_de10_lite.html) or generate custom traces in [`simulacao/`](https://github.com/josedercysilva/mips-cpu-verilog/tree/main/simulacao)
4. **Consolidated technical report (IEEEtran PDF):** [`docs/relatorio/relatorio_entrega_final.pdf`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/docs/relatorio/relatorio_entrega_final.pdf)
5. **Formal SVA verification (Yosys/MiniSat):** [`formal_test/`](https://github.com/josedercysilva/mips-cpu-verilog/tree/main/formal_test)
6. **DE10-Lite pinout and physical operation:** [`fpga/README.md`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/fpga/README.md)
