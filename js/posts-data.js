// Gerado automaticamente por scripts/build.py a partir de posts/posts.json
export const POSTS = [
  {
    "slug": "mips-pipeline-verilog",
    "pubDate": "2026-12-13",
    "tags": [
      "verilog",
      "mips",
      "fpga",
      "arquitetura",
      "rtl"
    ],
    "pt": {
      "title": "MIPS 32-bits Pipeline de 5 Estágios em Verilog: Hazards, Síntese na FPGA MAX 10 e Quando Ele Perde para o Monociclo",
      "description": "Implementação em Verilog HDL de um processador MIPS de 5 estágios na FPGA Intel MAX 10 (DE10-Lite), comparando Monociclo, Pipeline sem hazards e Pipeline completo em Fmax e tempo real.",
      "file": "posts/mips-pipeline-verilog/pt.md"
    },
    "en": {
      "title": "32-bit 5-Stage Pipelined MIPS in Verilog: Hazards, MAX 10 FPGA Synthesis, and When It Loses to Single-Cycle",
      "description": "Verilog HDL implementation of a 5-stage pipelined MIPS processor on the Intel MAX 10 FPGA (DE10-Lite), comparing Single-Cycle, Pipeline without hazard control, and Full-Hazard Pipeline in Fmax and wall-clock time.",
      "file": "posts/mips-pipeline-verilog/en.md"
    }
  },
  {
    "slug": "cent-runtime",
    "pubDate": "2026-11-19",
    "tags": [
      "c++17",
      "pim",
      "cxl",
      "llm",
      "pytorch"
    ],
    "pt": {
      "title": "cent_runtime: Runtime C++17 e C ABI para Arquitetura Near-Bank PIM (CENT)",
      "description": "Relatório técnico da implementação de um runtime em C++17 com C ABI nativa para despachar operações GEMV do Llama-2 7B em GDDR6-AiM via CXL 3.0.",
      "file": "posts/cent-runtime/pt.md"
    },
    "en": {
      "title": "cent_runtime: C++17 Runtime and C ABI for the CENT Near-Bank PIM Architecture",
      "description": "Technical report on implementing a C++17 runtime with a native C ABI to dispatch Llama-2 7B GEMV layers onto GDDR6-AiM over CXL 3.0.",
      "file": "posts/cent-runtime/en.md"
    }
  }
];
