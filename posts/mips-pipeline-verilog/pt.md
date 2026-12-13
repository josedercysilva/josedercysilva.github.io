Implementamos em Verilog HDL (IEEE 1364-2005), no repositório aberto [`mips-cpu-verilog`](https://github.com/josedercysilva/mips-cpu-verilog) em parceria com [Vinicius Menezes](https://github.com/vs0808), um processador MIPS de 32 bits com pipeline de 5 estágios (`IF`, `ID`, `EX`, `MEM`, `WB`), 16 instruções e prototipação física na placa Terasic DE10-Lite (FPGA Intel MAX 10). Para medir o custo real de cada decisão de microarquitetura, sintetizamos e comparamos três variantes no mesmo silício: o **Monociclo** (baseline), um **Pipeline sem controle de hazards** e o **Pipeline com controle completo de hazards**.

Os testes revelaram dois resultados contra-intuitivos:

1. A variante sem controle de hazards atingiu o maior clock da FPGA (**64,34 MHz**), mas executou o *Bubble Sort* até **1,82× mais lento** em tempo real do que o pipeline completo (**58,25 MHz**) devido à inserção de `nop`s.
2. Mesmo com forwarding e detecção de *Load-Use* em hardware, o pipeline venceu no *Bubble Sort* (`1,022×`), mas **perdeu para o Monociclo em código recursivo (`fib(7)`, `0,882×`)**.

---

## 1. Arquitetura do núcleo de 5 estágios

O processador adota arquitetura Harvard (ROM de instruções e RAM de dados separadas de 256 palavras × 32 bits) e suporta exatamente **16 instruções**: `add`, `sub`, `and`, `or`, `slt`, `nor`, `sll`, `jr`, `lw`, `sw`, `addi`, `slti`, `beq`, `bne`, `j` e `jal`.

Esse repertório foi definido como o subconjunto mínimo capaz de executar o algoritmo clássico de ordenação `sort`/`swap` (denominado *Bubble Sort* em Patterson & Hennessy, Cap. 2, embora opere por inserção com trocas adjacentes), traduzido em [`assembly-mips/sort.s`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/assembly-mips/sort.s) com chamada de sub-rotina, salvamento em pilha (`$sp`) e indexação por palavra (`sll`):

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

Todo o núcleo em [`src/`](https://github.com/josedercysilva/mips-cpu-verilog/tree/main/src) é composto por **20 módulos parametrizados** (`DATA_WIDTH`, `ADDR_WIDTH`, `MEM_DEPTH`, `REG_ADDR_WIDTH`) organizados em `datapath/`, `control/`, `memory/`, `pipeline/`, `hazard/` e integrados em [`src/mips_pipeline_top.v`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/src/mips_pipeline_top.v). O guia [`ARCHITECTURE.md`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/ARCHITECTURE.md) documenta o inventário completo dos 20 módulos, o passeio estágio a estágio e a tabela-verdade de controle das 16 instruções.

![Datapath completo do MIPS Pipeline de 5 estágios com controle de hazards](img/arquitetura_pipeline_mips.svg)

---

## 2. Onde a teoria do livro vira problema de RTL

Em diagramas didáticos, *forwarding*, *stalls* e *flushes* aparecem como caixas isoladas. Na prática em Verilog, os bugs surgem nos casos de borda entre estágios. Abaixo estão as quatro decisões que definem o comportamento do `src/`.

### Prioridade `EX/MEM > MEM/WB` e proteção de `$zero`

Na [`src/hazard/forwarding_unit.v`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/src/hazard/forwarding_unit.v), se duas instruções consecutivas escrevem no mesmo registrador antes de uma terceira lê-lo, o valor mais recente está em `EX/MEM` e deve prevalecer sobre `MEM/WB`. Além disso, `$zero` (`$0`) nunca pode ser encaminhado:

```verilog
// Encaminhamento para o operando A (rs)
if (ex_mem_reg_write && (ex_mem_write_reg != {REG_ADDR_WIDTH{1'b0}}) && (ex_mem_write_reg == id_ex_rs))
    forward_a = 2'b10;
else if (mem_wb_reg_write && (mem_wb_write_reg != {REG_ADDR_WIDTH{1'b0}}) && (mem_wb_write_reg == id_ex_rs))
    forward_a = 2'b01;
else
    forward_a = 2'b00;
```

### Encaminhamento de `jal -> jr $ra`, `WB -> ID` e bloqueio de `jr`

Três detalhes em [`src/mips_pipeline_top.v`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/src/mips_pipeline_top.v) evitam falhas silenciosas em chamadas de sub-rotina:

1. **Retorno imediato após `jal`:** quando `jal` está em `EX/MEM` (`mem_mem_to_reg == 2'b10`), o resultado ainda não passou pela ULA — o dado válido é `mem_pc_plus_4`:
   ```verilog
   wire [DATA_WIDTH-1:0] mem_forward_data = (mem_mem_to_reg == 2'b10) ? mem_pc_plus_4 : mem_alu_result;
   ```
2. **Write-through `WB -> ID` fora do `reg_file.v`:** dois multiplexadores no estágio `ID` de `mips_pipeline_top.v` encaminham `wb_write_data` diretamente para `id_read_data1/2` no mesmo ciclo da escrita. Manter isso fora de `reg_file.v` permitiu reutilizar o mesmo banco de registradores na variante sem controle de hazards.
3. **Zerar `reg_write` para `jr`:** no [`main_control.v`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/src/control/main_control.v), instruções Tipo-R saem com `reg_write = 1`. O top-level zera explicitamente esse sinal quando `id_is_jr` é verdadeiro (`id_reg_write = id_reg_write_raw & ~id_is_jr`), impedindo falsos gatilhos na `forwarding_unit`.

### Detecção de *Load-Use* sem gerar latches

Quando uma instrução no `ID` depende de um `lw` que está no `EX`, o encaminhamento não resolve a tempo porque o dado só sai da RAM no estágio `MEM`. A [`src/hazard/hazard_detection_unit.v`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/src/hazard/hazard_detection_unit.v) congela `PC` e `IF/ID` por 1 ciclo e seleciona sinais zerados para `ID/EX`:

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

### Flushes síncronos e prioridade do `next_pc`

Saltos incondicionais (`j`, `jal`) são resolvidos no estágio `ID` (`1` bolha via `if_id_flush`), enquanto desvios condicionais (`beq`, `bne`) e `jr` são resolvidos no `EX` (`2` bolhas via `if_id_flush` e `id_ex_flush`). Como uma instrução no `EX` é sempre mais antiga que uma no `ID`, `ex_branch_taken` e `ex_jr` têm prioridade sobre `id_jump_taken` na seleção de `next_pc`:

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

## 3. Síntese na FPGA MAX 10 e o paradoxo dos 64,34 MHz

Os três núcleos isolados foram sintetizados no Intel Quartus Prime 19.1 para a FPGA **Intel MAX 10 (`10M50DAF484C7G`)** com restrição de clock de 50,00 MHz (modelo *Slow 1200mV 85C*):

| Métrica | Monociclo ([`monociclo/`](https://github.com/josedercysilva/mips-cpu-verilog/tree/main/monociclo)) | Pipeline s/ Hazards ([`pipeline_sem_hazard/`](https://github.com/josedercysilva/mips-cpu-verilog/tree/main/pipeline_sem_hazard)) | Pipeline c/ Hazards ([`src/`](https://github.com/josedercysilva/mips-cpu-verilog/tree/main/src)) |
| :--- | :---: | :---: | :---: |
| **Logic Elements (LEs)** | `13.093 / 49.760` (`26%`) | `12.190 / 49.760` (`24%`) | `12.424 / 49.760` (`25%`) |
| **LUTs Combinacionais** | `7.926` (`16%`) | `8.020` (`16%`) | `8.312` (`17%`) |
| **Registradores Dedicados** | `9.217` (`19%`) | `9.611` (`19%`) | `9.614` (`19%`) |
| **Fmax (Slow 1200mV 85C)** | `45,31 MHz` (`22,07 ns`) | `64,34 MHz` (`15,54 ns`) | **58,25 MHz** (`17,17 ns`) |
| **Setup Slack (`clk` @ 50 MHz)** | `-2,070 ns` *(não fecha)* | `+4,457 ns` *(cumpre)* | **+2,833 ns** *(cumpre)* |

> **Nota:** *Pipeline s/ Hazards* refere-se ao pipeline **sem controle de hazards** em hardware ([`pipeline_sem_hazard/`](https://github.com/josedercysilva/mips-cpu-verilog/tree/main/pipeline_sem_hazard)); *Pipeline c/ Hazards* refere-se ao pipeline **com controle de hazards** em hardware ([`src/`](https://github.com/josedercysilva/mips-cpu-verilog/tree/main/src)).

![Frequência máxima das três arquiteturas frente ao oscilador de 50 MHz da DE10-Lite](img/fmax_fpga_max10.svg)

Adicionar o controle completo de hazards custou apenas **+234 LEs (+1,9%)** em relação ao pipeline sem controle, mantendo Fmax em **58,25 MHz** (acima dos 50 MHz nativos da placa, onde o Monociclo não fecha *timing*). Como a RAM de dados de `256 × 32 bits` possui leitura combinacional, o Quartus a infere em *flip-flops* e multiplexadores em LUTs (em vez de blocos BRAM M9K síncronos), o que explica os `~9.200–9.600` registradores dedicados e mantém o estágio `MEM` pesado no caminho crítico.

Na execução do `sort.bin` (até a ordenação da RAM), o paradoxo do clock maior aparece:

| Arquitetura / Firmware | Status | Instr. Estáticas (`nop`s) | Ciclos | CPI | Tempo Real (Fmax) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Pipeline s/ Hazards** — Original (`sort.bin`) | FAIL | `49` (`8`) | *timeout* | — | Corrompe dados / fluxo |
| **Pipeline s/ Hazards** — Bolhas (`sort_nops.bin`) | PASS | `97` (`56`) | `392` | `2,53` | `6.092,6 ns` (`1,82×` mais lento) |
| **Pipeline s/ Hazards** — Reordenado (`sort_reordenado.bin`) | PASS | `84` (`43`) | `361` | `2,33` | `5.610,8 ns` (`1,68×` mais lento) |
| **Monociclo** (`sort.bin`) | PASS | `49` (`8`) | `155` | `1,00` | `3.420,8 ns` |
| **Pipeline c/ Hazards** (`sort.bin`) | **PASS** | `49` (`8`) | **195** | **1,26** | **3.348,2 ns** |

![Tempo real de execução do sort.bin em Fmax nas quatro configurações funcionais](img/tempo_execucao_sort.svg)

Sem hardware de hazards, o programa original falha. Mitigar em software via [`montar_sem_hazard.py`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/pipeline_sem_hazard/montar_sem_hazard.py) com `nop`s mecânicos ou reordenamento de instruções eleva o CPI (calculado sobre as `155` instruções dinâmicas úteis do laço original) para `2,33–2,53`, fazendo o núcleo de **64,34 MHz** levar **5.610,8–6.092,6 ns** — muito atrás do pipeline com controle em hardware (**3.348,2 ns**).

---

## 4. Quando o pipeline perde para o monociclo

Comparando o Monociclo (`Tmin = 22,07 ns`) e o Pipeline com controle de hazards (`Tmin = 17,17 ns`) em três firmwares distintos:

| Firmware ([`assembly-mips/`](https://github.com/josedercysilva/mips-cpu-verilog/tree/main/assembly-mips)) | Mono (ciclos / tempo) | Pipeline (ciclos / tempo) | CPI / IPC | Speedup (Fmax) | Desperdício (`stalls` + `flushes`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `sort.bin` *(RAM ordenada)* | `155` / `3.420,8 ns` | `195` / `3.348,2 ns` | `1,26` / `0,79` | **1,022×** | `39` slots (`20,0%`) |
| `sort.bin` *(fim `jr $ra -> 0`)* | `187` / `4.127,1 ns` | `238` / `4.086,5 ns` | `1,27` / `0,79` | **1,010×** | `51` slots (`21,4%`) |
| `teste_isa.bin` *(16 instr.)* | `40` / `882,8 ns` | `50` / `858,5 ns` | `1,25` / `0,80` | **1,028×** | `9` slots (`18,0%`) |
| `teste_hazards.bin` *(`fib(7)`)* | `495` / `10.924,6 ns` | `721` / `12.379,6 ns` | `1,46` / `0,69` | **0,882×** | `225` slots (`31,2%`) |

![Anatomia dos ciclos no pipeline: ciclos úteis versus stalls e flushes de controle](img/anatomia_ciclos_pipeline.svg)

A conta é direta: como o ganho máximo de frequência do pipeline sobre o monociclo é `58,25 / 45,31 = 1,29×`, o pipeline só vence em tempo real quando **CPI < 1,29**.

No `sort.bin` e no `teste_isa.bin`, o CPI fica entre `1,25` e `1,27` e o pipeline vence. Já em [`teste_hazards.bin`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/assembly-mips/teste_hazards.s) (que executa a recursão dupla `fib(7)`, com espelho validado no MARS 4.5 em [`assembly-mips/mars/`](https://github.com/josedercysilva/mips-cpu-verilog/tree/main/assembly-mips/mars)), a alta densidade de desvios e chamadas (`beq`, `bne`, `jal`, `jr`) gera `66` flushes no EX (×2 ciclos) e `49` no ID (×1 ciclo). O desperdício sobe para **31,2%**, o CPI vai a **1,46** e o Monociclo termina em `10.924,6 ns` contra `12.379,6 ns` do Pipeline. O principal gargalo não são os *stalls* de dados, mas os **flushes de controle**.

---

## 5. Prototipação física na Terasic DE10-Lite

Para validar o processador em silício sem alterar o núcleo de `src/`, construímos uma camada SoC aditiva em [`fpga/`](https://github.com/josedercysilva/mips-cpu-verilog/tree/main/fpga) (com pinagem completa documentada em [`fpga/README.md`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/fpga/README.md)):

![Arquitetura do SoC MIPS Pipeline embarcado na Terasic DE10-Lite](img/arquitetura_soc_de10_lite.svg)

- [`fpga/mips_pipeline_soc.v`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/fpga/mips_pipeline_soc.v) adiciona leitura mapeada em memória (MMIO nos endereços `0x3E0..0x3F4`) no estágio `MEM` para o firmware [`sort_fpga_soc.s`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/fpga/sort_fpga_soc.s) ler o vetor inicial.
- [`fpga/lfsr_vec_gen.v`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/fpga/lfsr_vec_gen.v) entrega o vetor fixo `9 5 8 2 7 1` (`SW[3] = 0`) ou sorteia 6 dígitos `0..9` via LFSR de 32 bits @ 50 MHz (`SW[3] = 1`).
- [`fpga/de10_lite_top.v`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/fpga/de10_lite_top.v) implementa *Power-On Reset*, sincronização 2-FF e *debounce* (≈20 ms) para `KEY[1:0]`/`SW[9:0]`, divisor de clock em quatro regimes (passo manual em `KEY[1]`, `~2,98 Hz`, `~23,84 Hz` e `25 MHz`), espelho dos 6 dígitos nos displays `HEX5..HEX0` (com ponto decimal `DP` acendendo por 4 ciclos a cada escrita de `swap`), contador BCD de ciclos (`SW[9] = 1`) e telemetria de `done`, `dmem_we`, `stall`, `flush`, `run` e `pc[6:2]` em `LEDR[9:0]`.

A síntese completa com **71/71 pinos oficiais** fechou com **13.083 LEs (26%)**, **9.920 registradores (20%)**, **Fmax = 40,72 MHz** em `cpu_clk` (`136,80 MHz` em `MAX10_CLK1_50`) e **TNS = 0,000 ns**, ordenando `9 5 8 2 7 1` → `1 2 5 7 8 9` em **431 ciclos** na placa física.

<figure class="prose-figure">
  <video controls muted playsinline preload="metadata" poster="img/de10_lite_antes_ordenar.jpg">
    <source src="img/de10_lite_sort.mp4" type="video/mp4">
  </video>
  <figcaption>Execução real do Bubble Sort na Terasic DE10-Lite: 9 5 8 2 7 1 → 1 2 5 7 8 9 em 431 ciclos (1,10×, sem áudio).</figcaption>
</figure>

![Placa Terasic DE10-Lite antes da ordenação exibindo o vetor inicial 9 5 8 2 7 1 nos displays HEX5..HEX0](img/de10_lite_antes_ordenar.jpg)

![Placa Terasic DE10-Lite após a ordenação exibindo 1 2 5 7 8 9 com LEDR9 (done) aceso](img/de10_lite_depois_ordenar.jpg)

Para quem não possui a placa física, você pode [abrir o simulador interativo da DE10-Lite direto no navegador](simulador/simulador_de10_lite.html) — ele reproduz ciclo a ciclo os displays `HEX5..HEX0`, os LEDs `LEDR[9:0]` (`stall`, `flush`, `done`, `pc`) e o contador BCD a partir do trace real do RTL. Se quiser gerar novos traces ou testar vetores customizados (`VEC="9 8 6 4 2 0"`, `preset-lfsr`), o diretório [`simulacao/`](https://github.com/josedercysilva/mips-cpu-verilog/tree/main/simulacao) executa **100% o mesmo RTL e firmware da DE10-Lite** (`de10_lite_top.v` + `sort_fpga_soc.bin`) usando apenas `iverilog` e a biblioteca padrão do Python 3 (sem `.venv`).

---

## 6. Verificação e reprodutibilidade

- **Regressão RTL e FPGA (`make test-all`):** 14 bancadas unitárias/integração em [`tb/`](https://github.com/josedercysilva/mips-cpu-verilog/tree/main/tb) (0 warnings no `iverilog -g2012 -Wall`) + 4 rodadas do SoC MMIO + 5 cenários do wrapper físico DE10-Lite.
- **Verificação formal SVA ([`formal_test/`](https://github.com/josedercysilva/mips-cpu-verilog/tree/main/formal_test)):** provada via **Yosys / MiniSat (solver SAT)** em [`formal_forwarding_unit.sv`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/formal_test/formal_forwarding_unit.sv) (5 propriedades: proteção de `$zero`, prioridade `EX/MEM > MEM/WB`, dependência de `reg_write`, exclusão mútua e ausência de `2'b11`) e [`formal_top_control.sv`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/formal_test/formal_top_control.sv) (5 invariantes de barramento e controle).
- **Documentação viva:** o [`README.md`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/README.md) resume os comandos de uso, enquanto [`ARCHITECTURE.md`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/ARCHITECTURE.md) detalha os 20 módulos e [`AGENTS.md`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/AGENTS.md) define as invariantes de compilação e testes do repositório.

```bash
make test-all                     # Regressão completa (14/14 núcleo + suíte FPGA)
make benchmark                    # Comparativo Monociclo vs. Pipeline
make -C pipeline_sem_hazard run   # Simula original, sort_nops e sort_reordenado
make sim-web                      # Abre o simulador visual da DE10-Lite no navegador
make fpga-build && make fpga-pgm  # Síntese Quartus (71 pinos) e gravação na DE10-Lite
```

### Referências e links

1. **Repositório completo (MIT):** [`josedercysilva/mips-cpu-verilog`](https://github.com/josedercysilva/mips-cpu-verilog)
2. **Guia técnico de arquitetura e tabela-verdade das 16 instruções:** [`ARCHITECTURE.md`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/ARCHITECTURE.md)
3. **Simulador visual da DE10-Lite:** [abrir ao vivo no navegador](simulador/simulador_de10_lite.html) ou gerar novos traces em [`simulacao/`](https://github.com/josedercysilva/mips-cpu-verilog/tree/main/simulacao)
4. **Relatório técnico consolidado (IEEEtran PDF):** [`docs/relatorio/relatorio_entrega_final.pdf`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/docs/relatorio/relatorio_entrega_final.pdf)
5. **Verificação formal SVA (Yosys/MiniSat):** [`formal_test/`](https://github.com/josedercysilva/mips-cpu-verilog/tree/main/formal_test)
6. **Pinagem e operação física na DE10-Lite:** [`fpga/README.md`](https://github.com/josedercysilva/mips-cpu-verilog/blob/main/fpga/README.md)
