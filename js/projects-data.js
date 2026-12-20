// Gerado automaticamente por scripts/build.py a partir de posts/projects.json
export const PROJECTS = [
  {
    "id": "mips-cpu-verilog",
    "pinned": true,
    "year": "2026",
    "repo": "josedercysilva/mips-cpu-verilog",
    "repoUrl": "https://github.com/josedercysilva/mips-cpu-verilog",
    "articleSlug": "mips-pipeline-verilog",
    "demoUrl": "posts/mips-pipeline-verilog/simulador/simulador_de10_lite.html",
    "videoId": "de10-lite-sort",
    "license": "MIT",
    "primaryLanguage": "Verilog",
    "languageColor": "#b2b7f8",
    "languages": [
      "Verilog HDL",
      "MIPS Assembly",
      "Python"
    ],
    "tags": [
      "verilog",
      "mips",
      "fpga",
      "rtl",
      "pipeline",
      "de10-lite"
    ],
    "pt": {
      "category": "Arquitetura de Hardware & Processadores",
      "title": "Processador MIPS 32-bits Pipeline de 5 Estágios em Verilog HDL",
      "shortDesc": "Implementação de processador MIPS 32-bits (IF/ID/EX/MEM/WB) em Verilog HDL com forwarding, detecção de hazards e SoC na FPGA Intel MAX 10 (DE10-Lite).",
      "description": "Implementação completa de um processador MIPS de 32 bits em Verilog HDL (IEEE 1364-2005) comparando Monociclo, Pipeline sem controle de hazards e Pipeline completo de 5 estágios com Forwarding Unit, Hazard Detection Unit (Load-Use stall), flush síncrono e bypass WB→ID, sintetizado na FPGA Intel MAX 10 (Terasic DE10-Lite).",
      "highlights": [
        "58,25 MHz de Fmax no Quartus Prime (1,29× sobre o Monociclo de 45,31 MHz), usando 12.424 LEs (25%) e 3.348,2 ns no Bubble Sort.",
        "14/14 testbenches RTL no Icarus Verilog + verificação formal SVA (Yosys/MiniSat) cobrindo as 16 instruções da ISA e recursão dupla fib(7).",
        "Prototipação física em SoC MMIO (71 pinos) na DE10-Lite ordenando vetores em 431 ciclos nos displays HEX5..HEX0, com simulador web ciclo a ciclo."
      ],
      "demoLabel": "Simulador",
      "videoLabel": "Vídeo"
    },
    "en": {
      "category": "Hardware Architecture & Processor Design",
      "title": "32-bit 5-Stage Pipelined MIPS Processor in Verilog HDL",
      "shortDesc": "32-bit MIPS processor design (IF/ID/EX/MEM/WB) in Verilog HDL with forwarding, hazard detection, and physical SoC on Intel MAX 10 FPGA (DE10-Lite).",
      "description": "Complete 32-bit MIPS processor design in Verilog HDL (IEEE 1364-2005) comparing Single-Cycle, Pipeline without hazard control, and Full 5-stage Pipeline with Forwarding Unit, Hazard Detection Unit (Load-Use stall), synchronous flush, and WB→ID bypass, synthesized on the Intel MAX 10 FPGA (Terasic DE10-Lite).",
      "highlights": [
        "58.25 MHz Fmax in Quartus Prime (1.29× over Single-Cycle at 45.31 MHz), using 12,424 LEs (25%) and 3,348.2 ns wall-clock time on Bubble Sort.",
        "14/14 RTL testbenches in Icarus Verilog + SVA formal verification (Yosys/MiniSat) covering all 16 ISA instructions and double recursion fib(7).",
        "Physical 71-pin MMIO SoC on the DE10-Lite sorting arrays in 431 cycles on HEX5..HEX0 displays, paired with a cycle-accurate web simulator."
      ],
      "demoLabel": "Simulator",
      "videoLabel": "Video"
    }
  },
  {
    "id": "cent-pim-runtime",
    "pinned": true,
    "year": "2026",
    "repo": "josedercysilva/cent-pim-runtime",
    "repoUrl": "https://github.com/josedercysilva/cent-pim-runtime",
    "articleSlug": "cent-runtime",
    "license": "MIT",
    "primaryLanguage": "C++",
    "languageColor": "#f34b7d",
    "languages": [
      "C++17",
      "C ABI",
      "Python",
      "PyTorch"
    ],
    "tags": [
      "cent",
      "cxl",
      "pim",
      "pytorch",
      "c++17",
      "llm"
    ],
    "pt": {
      "category": "Sistemas de Baixo Nível & Processing-in-Memory",
      "title": "cent_runtime: Runtime C++17 e Ponte PyTorch para CENT (PIM sobre CXL 3.0)",
      "shortDesc": "Runtime C++17 com C ABI nativa e ponte zero-copy para PyTorch/NumPy acelerando GEMV do Llama-2 7B em GDDR6-AiM via CXL 3.0.",
      "description": "Runtime e hardware dispatcher de alto desempenho em C++17 com C ABI estável (libcent_runtime.so) e integração Python/PyTorch para a arquitetura Near-Bank PIM CENT (ASPLOS 2025), despachando projeções lineares densas (GEMV) em bancos GDDR6-AiM através de um switch CXL 3.0.",
      "highlights": [
        "Redução de 99,95% a 99,97% no tráfego externo de barramento CXL no decoding do Llama-2 7B (move ~16 KB de ativações em vez de ~32 MB de pesos).",
        "Buffer SRAM de 2 MB pré-alocado em C++17 sem overhead de exceções, empacotando comandos PIM em instruções binárias de 14 bytes.",
        "Divisão híbrida PIM (GEMV) + Host PyTorch (Softmax, RMSNorm, SiLU, RoPE) com validação numérica e integração opcional ao Ramulator 2.0."
      ]
    },
    "en": {
      "category": "Low-Level Systems & Processing-in-Memory",
      "title": "cent_runtime: C++17 Runtime & PyTorch Bridge for CENT (PIM over CXL 3.0)",
      "shortDesc": "C++17 runtime with native C ABI and zero-copy PyTorch/NumPy bridge accelerating Llama-2 7B GEMV on GDDR6-AiM over CXL 3.0.",
      "description": "High-performance C++17 runtime and hardware dispatcher with a stable C ABI (libcent_runtime.so) and Python/PyTorch integration for the CENT Near-Bank PIM architecture (ASPLOS 2025), dispatching dense linear projections (GEMV) onto GDDR6-AiM banks over a CXL 3.0 switch.",
      "highlights": [
        "99.95%–99.97% external CXL bus traffic reduction during Llama-2 7B decoding (moves ~16 KB activations instead of ~32 MB weight matrices).",
        "Pre-allocated 2 MB SRAM instruction buffer in exception-free C++17, packing PIM commands into 14-byte binary instructions.",
        "Hybrid split between Near-Bank PIM (GEMV) and Host PyTorch (Softmax, RMSNorm, SiLU, RoPE) with numerical validation and optional Ramulator 2.0 cycle simulation."
      ]
    }
  },
  {
    "id": "rt-mobile-robot-control",
    "pinned": true,
    "year": "2026",
    "repo": "josedercysilva/rt-mobile-robot-control",
    "repoUrl": "https://github.com/josedercysilva/rt-mobile-robot-control",
    "license": "MIT",
    "primaryLanguage": "C",
    "languageColor": "#a8b9cc",
    "languages": [
      "ISO C99",
      "POSIX Threads",
      "Linux PREEMPT_RT",
      "Python"
    ],
    "tags": [
      "c99",
      "posix-threads",
      "preempt-rt",
      "real-time",
      "sched-fifo",
      "control-systems"
    ],
    "pt": {
      "category": "Sistemas de Tempo Real & Concorrência POSIX",
      "title": "Controle e Simulação em Tempo Real de Robô Móvel Diferencial (ISO C99 / PREEMPT_RT)",
      "shortDesc": "Simulação concorrente multi-taxa (7 threads POSIX, SCHED_FIFO e Linux PREEMPT_RT) de robô móvel diferencial em ISO C99 com análise RTA e visualizador 2D.",
      "description": "Simulação concorrente em malha fechada multi-taxa de um robô móvel com tração diferencial implementada em ISO C99 e POSIX Threads, combinando linearização por realimentação, modelo de referência, herança de prioridade (PTHREAD_PRIO_INHERIT), análise formal de escalonabilidade (RTA) e visualizador espacial 2D.",
      "highlights": [
        "Redução de ~193,3× no pior caso de jitter sob carga híbrida com Linux PREEMPT_RT + SCHED_FIFO (de 12,6004 ms no SCHED_OTHER para 0,0652 ms).",
        "Arquitetura multi-taxa com 7 threads periódicas (10 ms a 50 ms) sem drift (clock_nanosleep + CLOCK_MONOTONIC), 6 canais IPC com PTHREAD_PRIO_INHERIT e estatística online O(1) via algoritmo de Welford.",
        "Análise formal de tempo de resposta (RTA) comprovando escalonabilidade (pior resposta Rg = 0,3409 ms ≤ 50 ms) e visualizador espacial 2D interativo em Python/Tkinter."
      ]
    },
    "en": {
      "category": "Real-Time Systems & POSIX Concurrency",
      "title": "Real-Time Simulation & Closed-Loop Control of a Differential-Drive Mobile Robot (ISO C99 / PREEMPT_RT)",
      "shortDesc": "Multi-rate concurrent simulation (7 POSIX threads, SCHED_FIFO & Linux PREEMPT_RT) of a differential mobile robot in ISO C99 with formal RTA and 2D visualizer.",
      "description": "Multi-rate closed-loop concurrent simulation of a differential-drive mobile robot built in ISO C99 and POSIX Threads, combining feedback linearization, reference-model tracking, priority inheritance (PTHREAD_PRIO_INHERIT), formal Response-Time Analysis (RTA), and an interactive 2D spatial visualizer.",
      "highlights": [
        "~193.3× worst-case jitter reduction under synthetic CPU/IPC load using Linux PREEMPT_RT + SCHED_FIFO (from 12.6004 ms under SCHED_OTHER down to 0.0652 ms).",
        "Multi-rate architecture across 7 periodic threads (10 ms to 50 ms) with drift-free timing (clock_nanosleep + CLOCK_MONOTONIC), 6 IPC channels with PTHREAD_PRIO_INHERIT, and O(1) online Welford statistics.",
        "Formal Response-Time Analysis (RTA) proving schedulability (worst-case response Rg = 0.3409 ms ≤ 50 ms) paired with an interactive 2D spatial visualizer in Python/Tkinter."
      ]
    }
  }
];
