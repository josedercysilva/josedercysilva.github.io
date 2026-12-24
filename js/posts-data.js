// Gerado automaticamente por scripts/build.py a partir de posts/posts.json
export const POSTS = [
  {
    "slug": "mips-pipeline-verilog",
    "kind": "report",
    "priority": 10,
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
    "kind": "report",
    "priority": 9,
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
  },
  {
    "slug": "cxl-compute-express-link",
    "kind": "note",
    "priority": 6,
    "pubDate": "2026-12-15",
    "tags": [
      "cxl",
      "hardware",
      "architecture",
      "linux"
    ],
    "pt": {
      "title": "O que é CXL (Compute Express Link)? Como funciona em cima do PCIe e o que muda com o CXL 3.0",
      "description": "Visão técnica de coerência de cache (CXL.cache/CXL.mem), dispositivos Type 1–3, memory pooling e como o CXL 3.0 viabiliza inferência de LLMs sem GPU.",
      "file": "posts/cxl-compute-express-link/pt.md"
    },
    "en": {
      "title": "What Is CXL (Compute Express Link)? How It Works Over PCIe and What Changes with CXL 3.0",
      "description": "Technical overview of cache coherence (CXL.cache/CXL.mem), Type 1–3 devices, memory pooling, and how CXL 3.0 enables GPU-free LLM inference.",
      "file": "posts/cxl-compute-express-link/en.md"
    }
  },
  {
    "slug": "processing-in-memory-pim",
    "kind": "note",
    "priority": 6,
    "pubDate": "2026-12-19",
    "tags": [
      "pim",
      "hardware",
      "architecture",
      "ai"
    ],
    "pt": {
      "title": "O que é Processamento em Memória (PIM)? Por que não é colocar uma CPU dentro da RAM",
      "description": "Por que não faz sentido colocar uma CPU na DRAM, como o PIM ataca o Memory Wall, os níveis PUM, Near-Bank PIM e PNM e a divisão híbrida na inferência de LLMs.",
      "file": "posts/processing-in-memory-pim/pt.md"
    },
    "en": {
      "title": "What Is Processing-in-Memory (PIM)? Why It Is Not Putting a CPU Inside RAM",
      "description": "Why putting a full CPU inside DRAM hits physical limits, how PIM addresses the Memory Wall, the PUM / Near-Bank PIM / PNM levels, and hybrid CPU/PIM execution for LLM inference.",
      "file": "posts/processing-in-memory-pim/en.md"
    }
  },
  {
    "slug": "ebpf-xdp-linux-kernel",
    "kind": "note",
    "priority": 6,
    "pubDate": "2026-12-24",
    "tags": [
      "ebpf",
      "xdp",
      "linux",
      "kernel",
      "networking"
    ],
    "pt": {
      "title": "O que são eBPF e XDP no Kernel Linux? Filtragem de Pacotes Antes do sk_buff",
      "description": "Como eBPF e XDP resolvem o dilema entre Ring 0 e isolamento no Linux, filtrando pacotes no driver antes do sk_buff — comparados a iptables/Netfilter e LKMs.",
      "file": "posts/ebpf-xdp-linux-kernel/pt.md"
    },
    "en": {
      "title": "What Are eBPF and XDP in the Linux Kernel? Packet Filtering Before sk_buff",
      "description": "How eBPF and XDP resolve the Ring 0 vs. isolation trade-off in Linux, filtering packets at the NIC driver before sk_buff — compared with Netfilter and LKMs.",
      "file": "posts/ebpf-xdp-linux-kernel/en.md"
    }
  }
];
