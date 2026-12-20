Sou **José Dercy Silva** (**José Dercy**), graduando em Engenharia de Computação na Universidade Federal do Amazonas (UFAM), em Manaus. Meu trabalho se concentra na interseção entre sistemas de baixo nível (C, Kernel Linux, tempo real e arquitetura de hardware em Verilog) e desenvolvimento fullstack (Java, TypeScript, Python, SQL e aplicações web).

Sempre tive curiosidade de abrir a "caixa-preta" das ferramentas que uso no dia a dia: além de desenvolver aplicações web, APIs e bancos de dados, gosto de descer o nível de abstração para entender como o sistema operacional agenda *threads*, como a memória é gerenciada em C e como o código executa no hardware. Criei este espaço para documentar estudos, projetos e notas técnicas ao longo dessa trajetória.

---

## Experiência & Atuação Acadêmica

- **Bolsista de P&D — Projeto SUPER** (Samsung / UFAM): Atuação no CETELI (240 horas) em atividades de engenharia, prototipagem rápida e modelagem técnica dentro do programa de cooperação tecnológica entre a Samsung e a UFAM.
- **Monitor Acadêmico de POO** (IComp / UFAM): Suporte direto a turmas de graduação em Programação Orientada a Objetos em Java, auxiliando na modelagem de classes, encapsulamento, herança, polimorfismo, interfaces, coleções (`java.util`) e depuração de código.
- **Liderança Técnica** (Arquitetura de Computadores): Coordenação de equipe no projeto dos processadores MIPS de 32 bits (Monociclo e Pipeline de 5 estágios) em Verilog HDL, definindo contratos de barramento, fluxo de Pull Requests no GitHub e validação por testbenches unitários.

---

## Projetos de Sistemas, Kernel & Concorrência

- **Kernel Linux Upstream & PREEMPT_RT** (`7.2.y` / `6.6 LTS`): Clonagem e compilação da árvore estável oficial mantida por Greg Kroah-Hartman, customização completa via `Kconfig` (mantendo suporte a Rust no kernel e metadados BTF, com remoção de símbolos DWARF redundantes), empacotamento nativo via `pacman-pkg` e validação de boot em bare-metal (`7.2.7-jdercy-greg+`). Inclui investigação prática de falhas de driver (`i915`) sob kernel de tempo real.
- **Controle & Simulação Concorrente em Tempo Real** (ISO C99 / POSIX Threads / `PREEMPT_RT`): Malha fechada multi-taxa de um robô móvel diferencial distribuída em 7 threads periódicas (`10 ms` a `50 ms`) sem *drift* (`clock_nanosleep` com `CLOCK_MONOTONIC`), 6 canais IPC com `PTHREAD_PRIO_INHERIT`, análise formal de escalonabilidade (RTA) e visualizador 2D — reduzindo o pior *jitter* sob carga em ~193,3× sob `PREEMPT_RT + SCHED_FIFO` (`0,0652 ms`). <span class="about-item-links"><a class="project-link-pill primary" href="https://github.com/josedercysilva/rt-mobile-robot-control">GitHub ↗</a></span>
- **Runtime Processing-in-Memory — `cent_runtime`** (C++17 / C ABI / PyTorch): Hardware dispatcher em C++17 com C ABI estável (`libcent_runtime.so`) e ponte zero-copy para PyTorch voltado à arquitetura Near-Bank PIM CENT (ASPLOS 2025, GDDR6-AiM via CXL 3.0), traduzindo projeções `GEMV` do Llama-2 7B em pacotes binários de 14 bytes na SRAM de 2 MB (99,95%–99,97% menos tráfego externo) com integração ao Ramulator 2.0. <span class="about-item-links"><a class="project-link-pill primary" href="https://github.com/josedercysilva/cent-pim-runtime">GitHub ↗</a><a class="project-link-pill" href="/pt/cent-runtime/">Artigo Técnico →</a></span>
- **Processamento Paralelo de Imagens** (Go / Concorrência): Aplicação concorrente para filtros de imagem (*Box Blur* e *Escala de Cinza*) usando *goroutines* e particionamento matricial, com suíte de benchmarks comparando *speedup* real, saturação de CPU e custo de *context switch* frente à Lei de Amdahl. <span class="about-item-links"><a class="project-link-pill primary" href="https://github.com/josedercysilva/go-concurrent-image-filters">GitHub ↗</a></span>

---

## Hardware, Arquitetura & Algoritmos em Baixo Nível

- **Processador MIPS 32-bits Pipeline de 5 Estágios & Monociclo** (Verilog HDL / FPGA): Projeto parametrizado comparando Monociclo (45,31 MHz), Pipeline sem controle de hazards e Pipeline completo (`IF/ID/EX/MEM/WB`, 58,25 MHz, 1,29× em Fmax) com *Forwarding*, *Hazard Detection* e *flushes* síncronos — validado com 14 testbenches RTL, prova formal SVA (Yosys/MiniSat), SoC MMIO na placa Terasic DE10-Lite (FPGA Intel MAX 10) e simulador web ciclo a ciclo. <span class="about-item-links"><a class="project-link-pill primary" href="https://github.com/josedercysilva/mips-cpu-verilog">GitHub ↗</a><a class="project-link-pill" href="/pt/mips-pipeline-verilog/">Artigo Técnico →</a><a class="project-link-pill" href="/posts/mips-pipeline-verilog/simulador/simulador_de10_lite.html">Simulador →</a><a class="project-link-pill" href="/pt/mips-pipeline-verilog/video/de10-lite-sort/">Vídeo →</a></span>
- **CPU 8-bits SAP-1 & Sistemas Digitais** (Verilog HDL / FPGA): Implementação em Verilog sintetizável de uma CPU 8-bits SAP-1 (barramento W-bus, PC, MAR, IR, ALU, sequenciador de microinstruções e mini-compilador) e de uma FSM síncrona de Blackjack na FPGA DE10-Lite, simuladas no Icarus Verilog / GTKWave e sintetizadas no Quartus Prime. Complementado pela formação ChampionCHIP (133h+ em microeletrônica e RISC-V). <span class="about-item-links"><a class="project-link-pill primary" href="https://github.com/josedercysilva/core-8bits">GitHub (SAP-1) ↗</a><a class="project-link-pill" href="https://github.com/josedercysilva/fpga-blackjack-fsm">GitHub (Blackjack FSM) ↗</a></span>
- **Validador Sintático O(1)** (C): Motor modular em C puro para verificação de delimitadores balanceados (`()`, `[]`, `{}`, `$?`), utilizando tabela de busca direta indexada em ASCII (256 bytes) e pilha dinâmica dimensionada pela entrada para evitar *buffer overflow*. <span class="about-item-links"><a class="project-link-pill primary" href="https://github.com/josedercysilva/c-lexical-validator">GitHub ↗</a></span>
- **Árvore AVL Balanceada** (ANSI C89): Implementação de árvore binária de busca auto-balanceada (rotações LL, RR, LR, RL) escrita em ANSI C89 estrito, com `Makefile` e documentação Doxygen. <span class="about-item-links"><a class="project-link-pill primary" href="https://github.com/josedercysilva/arvore-avl">GitHub ↗</a></span>
- **Algoritmos em Grafos & Interpretador de Matrizes** (C++17 / C): Repositório modular reunindo uma biblioteca de grafos direcionados e ponderados em C++17 (`Graph`, `Vertex`, `Edge` com listas de adjacência, `BFS`, `DFS`, `Dijkstra` com reconstrução de rota e carregador de arquivos `.edges` sem dependências externas) e um interpretador interativo de matrizes em C com *parser* de comandos, tabela de símbolos, alocação linear contígua e coleta de lixo via `tgc`. <span class="about-item-links"><a class="project-link-pill primary" href="https://github.com/josedercysilva/applied-algorithms-and-structures">GitHub ↗</a></span>


---

## Desenvolvimento Web

- **Portfólio & Plataforma de Publicações ([`josedercysilva.github.io`](/))** (HTML5 / CSS3 / JavaScript ES Modules / Python): Este site, construído sem frameworks pesados com arquitetura modular em JavaScript puro, pré-renderizador estático em Python (`scripts/build.py`), internacionalização (`PT`/`EN`), alternância de tema claro/escuro, renderização de artigos em Markdown e SEO/GEO estruturado (`JSON-LD`, `sitemap.xml`, RSS e `llms.txt`). <span class="about-item-links"><a class="project-link-pill primary" href="https://github.com/josedercysilva/josedercysilva.github.io">GitHub ↗</a></span>

---

## Stack & Contato

- **Linguagens:** C (C89/C99), C++17, Java, Verilog HDL, Go, TypeScript/JavaScript, Python, SQL, Bash.
- **Sistemas & Hardware:** Kernel Linux (`Kconfig`, `PREEMPT_RT`), POSIX Threads, QEMU/KVM, FPGA Intel MAX 10, Icarus Verilog, GTKWave, Quartus Prime, Yosys.
- **Ferramentas:** GCC/Clang, GNU Binutils, Make, CMake, Git (`git bisect`, Conventional Commits), PostgreSQL, Linux (`Manjaro` / `Fedora`).

Links diretos para código, trajetória profissional e contato:

<div class="about-contact-links">
  <a class="contact-pill" href="https://github.com/josedercysilva" title="github.com/josedercysilva"><span class="contact-pill-icon icon-github" aria-hidden="true"><svg width="13" height="13" viewBox="0 0 24 24" fill="currentColor"><path fill-rule="evenodd" clip-rule="evenodd" d="M12 2C6.477 2 2 6.484 2 12.017c0 4.425 2.865 8.18 6.839 9.504.5.092.682-.217.682-.483 0-.237-.008-.868-.013-1.703-2.782.605-3.369-1.343-3.369-1.343-.454-1.158-1.11-1.466-1.11-1.466-.908-.62.069-.608.069-.608 1.003.07 1.53 1.032 1.53 1.032.892 1.53 2.341 1.088 2.91.832.092-.647.35-1.088.636-1.338-2.22-.253-4.555-1.113-4.555-4.951 0-1.093.39-1.988 1.029-2.688-.103-.253-.446-1.272.098-2.65 0 0 .84-.27 2.75 1.026A9.564 9.564 0 0112 6.844c.85.004 1.705.115 2.504.337 1.909-1.296 2.747-1.027 2.747-1.027.546 1.379.202 2.398.1 2.651.64.7 1.028 1.595 1.028 2.688 0 3.848-2.339 4.695-4.566 4.943.359.309.678.92.678 1.855 0 1.338-.012 2.419-.012 2.747 0 .268.18.58.688.482A10.019 10.019 0 0022 12.017C22 6.484 17.522 2 12 2z"/></svg></span><span>GitHub</span></a>
  <a class="contact-pill" href="https://www.linkedin.com/in/josedercysilva" title="linkedin.com/in/josedercysilva"><span class="contact-pill-icon icon-linkedin" aria-hidden="true"><svg width="12" height="12" viewBox="0 0 24 24" fill="currentColor"><path d="M19 0h-14c-2.761 0-5 2.239-5 5v14c0 2.761 2.239 5 5 5h14c2.762 0 5-2.239 5-5v-14c0-2.761-2.238-5-5-5zm-11 19h-3v-11h3v11zm-1.5-12.268c-.966 0-1.75-.79-1.75-1.764s.784-1.764 1.75-1.764 1.75.79 1.75 1.764-.783 1.764-1.75 1.764zm13.5 12.268h-3v-5.604c0-3.368-4-3.113-4 0v5.604h-3v-11h3v1.765c1.396-2.586 7-2.777 7 2.476v6.759z"/></svg></span><span>LinkedIn</span></a>
  <a class="contact-pill" href="https://www.tabnews.com.br/josedercysilva" title="tabnews.com.br/josedercysilva"><span class="contact-pill-icon icon-tabnews" aria-hidden="true"><svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/></svg></span><span>TabNews</span></a>
  <a class="contact-pill" href="https://dev.to/josedercysilva" title="dev.to/josedercysilva"><span class="contact-pill-icon icon-dev" aria-hidden="true"><svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor"><text x="12" y="15.5" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="9.5" font-weight="800" letter-spacing="-0.4">DEV</text></svg></span><span>DEV Community</span></a>
  <a class="contact-pill" href="mailto:josedercysilva@gmail.com" title="josedercysilva@gmail.com"><span class="contact-pill-icon icon-email" aria-hidden="true"><svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/></svg></span><span>E-mail</span></a>
</div>
