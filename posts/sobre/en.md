I'm **José Dercy Silva** (**José Dercy**), a Computer Engineering undergraduate at the Federal University of Amazonas (UFAM) in Manaus, Brazil. My work sits at the intersection of low-level systems (C, Linux Kernel, real-time concurrency, and Verilog hardware architecture) and fullstack software development (Java, TypeScript, Python, SQL, and web applications).

I've always liked opening the "black box" of the tools I use every day: beyond building web applications, APIs, and databases, I enjoy dropping down the abstraction stack to understand how the operating system schedules threads, how memory is managed in C, and how code actually executes on hardware. I built this space to document my studies, engineering projects, and technical notes along the way.

---

## Experience & Academic Roles

- **R&D Fellow — SUPER Project** (Samsung / UFAM): 240 hours at CETELI working on engineering, rapid prototyping, and technical modeling within the Samsung–UFAM technology cooperation program.
- **Object-Oriented Programming Teaching Assistant** (IComp / UFAM): Hands-on mentoring for undergraduate Java classes covering class modeling, encapsulation, inheritance, polymorphism, interfaces, collections (`java.util`), and code debugging.
- **Tech Lead** (Computer Architecture): Led an engineering team designing 32-bit MIPS processors (Single-Cycle and 5-Stage Pipeline) in Verilog HDL, defining bus contracts, GitHub Pull Request workflows, and unit testbench validation.

---

## Systems, Kernel & Concurrency Projects

- **Upstream Linux Kernel & PREEMPT_RT** (`7.2.y` / `6.6 LTS`): Cloned and built the official stable kernel tree maintained by Greg Kroah-Hartman, authored a custom `Kconfig` (retaining kernel Rust support and BTF metadata while stripping redundant DWARF symbols), packaged natively via `pacman-pkg`, and validated bare-metal boot (`7.2.7-jdercy-greg+`). Includes root-cause investigation of Intel `i915` driver issues under real-time kernels.
- **Real-Time Control & Concurrent Simulation** (ISO C99 / POSIX Threads / `PREEMPT_RT`): Multi-rate closed-loop differential mobile robot simulation across 7 periodic threads (`10 ms` to `50 ms`) with drift-free absolute timing (`clock_nanosleep` + `CLOCK_MONOTONIC`), 6 IPC channels with `PTHREAD_PRIO_INHERIT`, formal Response-Time Analysis (RTA), and a 2D visualizer — cutting worst-case jitter under load by ~193.3× on `PREEMPT_RT + SCHED_FIFO` (`0.0652 ms`). <span class="about-item-links"><a class="project-link-pill primary" href="https://github.com/josedercysilva/rt-mobile-robot-control">GitHub ↗</a><a class="project-link-pill" href="/en/projects/#proj-rt-mobile-robot-control">Details →</a></span>
- **Processing-in-Memory Runtime — `cent_runtime`** (C++17 / C ABI / PyTorch): Hardware dispatcher in C++17 with a stable C ABI (`libcent_runtime.so`) and zero-copy Python/PyTorch bridge for the CENT Near-Bank PIM architecture (ASPLOS 2025, GDDR6-AiM over CXL 3.0), lowering Llama-2 7B `GEMV` projections into 14-byte descriptors in a 2 MB SRAM buffer (99.95%–99.97% lower external bus traffic) and integrating with Ramulator 2.0. <span class="about-item-links"><a class="project-link-pill primary" href="https://github.com/josedercysilva/cent-pim-runtime">GitHub ↗</a><a class="project-link-pill" href="/en/cent-runtime/">Technical Article →</a></span>
- **Parallel Image Processing** (Go / Concurrency): Concurrent image filters (*Box Blur* and *Grayscale*) built with *goroutines* and matrix partitioning, paired with empirical benchmarks measuring speedup, CPU saturation, and context-switch overhead against Amdahl's Law. <span class="about-item-links"><a class="project-link-pill primary" href="https://github.com/josedercysilva/go-concurrent-image-filters">GitHub ↗</a></span>

---

## Hardware, Architecture & Low-Level Algorithms

- **32-bit 5-Stage Pipelined & Single-Cycle MIPS Processors** (Verilog HDL / FPGA): Parameterized design comparing Single-Cycle (45.31 MHz), Pipeline without hazard control, and Full-Hazard 5-stage Pipeline (`IF/ID/EX/MEM/WB`, 58.25 MHz, 1.29× higher Fmax) with *Forwarding*, *Hazard Detection*, and synchronous flushes — verified across 14 RTL testbenches, formal SVA proofs (Yosys/MiniSat), physical MMIO SoC on the Terasic DE10-Lite (Intel MAX 10 FPGA), and a cycle-accurate web simulator. <span class="about-item-links"><a class="project-link-pill primary" href="https://github.com/josedercysilva/mips-cpu-verilog">GitHub ↗</a><a class="project-link-pill" href="/en/mips-pipeline-verilog/">Technical Article →</a><a class="project-link-pill" href="/posts/mips-pipeline-verilog/simulador/simulador_de10_lite.html">Simulator →</a><a class="project-link-pill" href="/en/mips-pipeline-verilog/video/de10-lite-sort/">Video →</a></span>
- **8-bit SAP-1 CPU & FPGA Digital Systems** (Verilog HDL / FPGA): Synthesizable Verilog implementation of an 8-bit SAP-1 CPU (W-bus, PC, MAR, IR, ALU, microinstruction sequencer, and mini-compiler) and a hardware-validated Blackjack FSM on the DE10-Lite FPGA, simulated with Icarus Verilog / GTKWave and synthesized in Quartus Prime. Complemented by the ChampionCHIP program (133+ hours in microelectronics and RISC-V). <span class="about-item-links"><a class="project-link-pill primary" href="https://github.com/josedercysilva/core-8bits">GitHub (SAP-1) ↗</a><a class="project-link-pill" href="https://github.com/josedercysilva/fpga-blackjack-fsm">GitHub (Blackjack FSM) ↗</a></span>
- **O(1) Syntax Validator** (C): Modular C engine for balanced-delimiter validation (`()`, `[]`, `{}`, `$?`) using a direct 256-byte ASCII lookup table and an input-sized dynamic stack to prevent buffer overflows. <span class="about-item-links"><a class="project-link-pill primary" href="https://github.com/josedercysilva/c-lexical-validator">GitHub ↗</a></span>
- **Self-Balancing AVL Tree** (ANSI C89): Complete binary search tree implementation (LL, RR, LR, RL rotations) in strict ANSI C89 with `Makefile` automation and Doxygen docs. <span class="about-item-links"><a class="project-link-pill primary" href="https://github.com/josedercysilva/arvore-avl">GitHub ↗</a></span>
- **Graph Algorithms & Interactive Matrix Interpreter** (C++17 / C): Modular repository pairing a zero-dependency C++17 directed/weighted graph library (adjacency-list `Graph`/`Vertex`/`Edge` core, `BFS`, `DFS`, `Dijkstra` with path reconstruction, and `.edges` file loader) with an interactive C matrix interpreter featuring a command parser, symbol table, contiguous flat-array storage, and `tgc` garbage collection. <span class="about-item-links"><a class="project-link-pill primary" href="https://github.com/josedercysilva/applied-algorithms-and-structures">GitHub ↗</a></span>


---

## Web Development

- **Portfolio & Technical Publishing Platform ([`josedercysilva.github.io`](/))** (HTML5 / CSS3 / JavaScript ES Modules / Python): This site, built without heavy frameworks using modular vanilla JavaScript, a Python static pre-renderer (`scripts/build.py`), `PT`/`EN` internationalization, light/dark theme switching, Markdown article rendering, and structured SEO/GEO (`JSON-LD`, `sitemap.xml`, RSS, and `llms.txt`). <span class="about-item-links"><a class="project-link-pill primary" href="https://github.com/josedercysilva/josedercysilva.github.io">GitHub ↗</a></span>

---

## Stack & Contact

- **Languages:** C (C89/C99), C++17, Java, Verilog HDL, Go, TypeScript/JavaScript, Python, SQL, Bash.
- **Systems & Hardware:** Linux Kernel (`Kconfig`, `PREEMPT_RT`), POSIX Threads, QEMU/KVM, Intel MAX 10 FPGA, Icarus Verilog, GTKWave, Quartus Prime, Yosys.
- **Tooling:** GCC/Clang, GNU Binutils, Make, CMake, Git (`git bisect`, Conventional Commits), PostgreSQL, Linux (`Manjaro` / `Fedora`).

Direct links for code, background, and contact:

<div class="about-contact-links">
  <a class="contact-pill" href="https://github.com/josedercysilva" title="github.com/josedercysilva"><span class="contact-pill-icon icon-github" aria-hidden="true"><svg width="13" height="13" viewBox="0 0 24 24" fill="currentColor"><path fill-rule="evenodd" clip-rule="evenodd" d="M12 2C6.477 2 2 6.484 2 12.017c0 4.425 2.865 8.18 6.839 9.504.5.092.682-.217.682-.483 0-.237-.008-.868-.013-1.703-2.782.605-3.369-1.343-3.369-1.343-.454-1.158-1.11-1.466-1.11-1.466-.908-.62.069-.608.069-.608 1.003.07 1.53 1.032 1.53 1.032.892 1.53 2.341 1.088 2.91.832.092-.647.35-1.088.636-1.338-2.22-.253-4.555-1.113-4.555-4.951 0-1.093.39-1.988 1.029-2.688-.103-.253-.446-1.272.098-2.65 0 0 .84-.27 2.75 1.026A9.564 9.564 0 0112 6.844c.85.004 1.705.115 2.504.337 1.909-1.296 2.747-1.027 2.747-1.027.546 1.379.202 2.398.1 2.651.64.7 1.028 1.595 1.028 2.688 0 3.848-2.339 4.695-4.566 4.943.359.309.678.92.678 1.855 0 1.338-.012 2.419-.012 2.747 0 .268.18.58.688.482A10.019 10.019 0 0022 12.017C22 6.484 17.522 2 12 2z"/></svg></span><span>GitHub</span></a>
  <a class="contact-pill" href="https://www.linkedin.com/in/josedercysilva" title="linkedin.com/in/josedercysilva"><span class="contact-pill-icon icon-linkedin" aria-hidden="true"><svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor"><path d="M19 0h-14c-2.761 0-5 2.239-5 5v14c0 2.761 2.239 5 5 5h14c2.762 0 5-2.239 5-5v-14c0-2.761-2.238-5-5-5zm-11 19h-3v-11h3v11zm-1.5-12.268c-.966 0-1.75-.79-1.75-1.764s.784-1.764 1.75-1.764 1.75.79 1.75 1.764-.783 1.764-1.75 1.764zm13.5 12.268h-3v-5.604c0-3.368-4-3.113-4 0v5.604h-3v-11h3v1.765c1.396-2.586 7-2.777 7 2.476v6.759z"/></svg></span><span>LinkedIn</span></a>
  <a class="contact-pill" href="https://www.tabnews.com.br/josedercysilva" title="tabnews.com.br/josedercysilva"><span class="contact-pill-icon icon-tabnews" aria-hidden="true"><svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/></svg></span><span>TabNews</span></a>
  <a class="contact-pill" href="https://dev.to/josedercysilva" title="dev.to/josedercysilva"><span class="contact-pill-icon icon-dev" aria-hidden="true"><svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor"><text x="12" y="15.5" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="9.5" font-weight="800" letter-spacing="-0.4">DEV</text></svg></span><span>DEV Community</span></a>
  <a class="contact-pill" href="mailto:josedercysilva@gmail.com" title="josedercysilva@gmail.com"><span class="contact-pill-icon icon-email" aria-hidden="true"><svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/></svg></span><span>Email</span></a>
</div>
