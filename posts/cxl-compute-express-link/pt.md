**CXL (Compute Express Link)** é um padrão aberto de interconexão de alta velocidade e baixa latência construído sobre a camada física do PCI Express (PCIe). Ele foi criado para permitir que CPUs, aceleradores e módulos de expansão compartilhem memória com coerência de cache — algo que o PCIe tradicional não oferece de forma nativa.

Na prática, o CXL ataca um dos gargalos mais antigos da arquitetura de servidores modernos: o limite físico de quanta memória RAM (e quanta banda) é possível conectar diretamente aos pinos de uma CPU.

---

## 1. Por que o PCIe tradicional não basta?

Em um servidor convencional, cada CPU possui um número fixo de canais de memória DDR (os slots DIMM na placa-mãe). Quando o número de núcleos cresce ou a carga de trabalho exige centenas de gigabytes de RAM (como bancos de dados em memória ou inferência de LLMs), surgem três problemas:

- **Limite de capacidade e banda por soquete:** não dá para simplesmente adicionar mais canais DDR sem aumentar drasticamente o custo e o número de pinos da CPU.
- **Memória isolada em aceleradores:** dispositivos conectados via PCIe tradicional (como GPUs e FPGAs) operam em um espaço de memória separado do host. Para trocar dados em alta taxa, o software precisa gerenciar cópias explícitas via DMA entre a RAM da CPU e a memória do dispositivo, sem garantia automática de coerência de cache.
- **Memória ociosa (*stranded memory*):** em data centers, um servidor frequentemente fica sem CPU disponível enquanto ainda tem dezenas de gigabytes de RAM livres que outros nós não conseguem aproveitar.

O CXL reaproveita a infraestrutura elétrica e mecânica do PCIe, mas substitui o modelo rígido de I/O por um conjunto de protocolos capazes de tratar memória remota como parte coerente do sistema.

---

## 2. Como o CXL funciona: os três subprotocolos

A especificação do CXL define três subprotocolos multiplexados sobre o mesmo barramento físico PCIe:

| Subprotocolo | Função principal | Como atua na prática |
| :--- | :--- | :--- |
| `CXL.io` | Descoberta, configuração, interrupções e I/O tradicional | Equivalente funcional ao PCIe padrão; obrigatório em todos os dispositivos CXL |
| `CXL.cache` | Acesso coerente do dispositivo à memória do host | Permite que um acelerador mantenha cópias em cache de dados da RAM da CPU sem quebrar coerência |
| `CXL.mem` | Acesso coerente da CPU à memória do dispositivo | Permite que a CPU acesse e mantenha em cache a memória da placa CXL diretamente com `load`/`store` (semântica *Write-Back*, sem DMA) |

O salto arquitetural está principalmente no `CXL.mem` e no `CXL.cache`: diferente do MMIO convencional sobre PCIe (não-cacheável ou *Write-Combining*), o controlador mapeia a memória do dispositivo no espaço cacheável do host e mantém a coerência em hardware entre as caches do processador e a memória anexada.

```text
+---------------------------+     Barramento PCIe (5.0 / 6.0)      +---------------------------+
|         Host CPU          | <======== CXL.io (controle / DMA) ==> |      Dispositivo CXL      |
|    (Caches + RAM Local)   | <====== CXL.cache (dev -> host RAM) > |  (Acelerador ou Memória)  |
|                           | <====== CXL.mem (host -> dev RAM) ==> |                           |
+---------------------------+                                      +---------------------------+
```

---

## 3. Os 3 tipos de dispositivos CXL (Type 1, Type 2 e Type 3)

Nem todo dispositivo precisa implementar os três subprotocolos. Por isso, a especificação agrupa o hardware em três categorias:

| Tipo | Subprotocolos | Papel | Exemplos típicos |
| :--- | :--- | :--- | :--- |
| **Type 1** | `CXL.io` + `CXL.cache` | Aceleradores sem memória local exposta ao host que precisam acessar a RAM da CPU com coerência | SmartNICs, aceleradores de rede ou compressão |
| **Type 2** | `CXL.io` + `CXL.cache` + `CXL.mem` | Aceleradores com memória própria e coerência bidirecional com o host | GPUs, FPGAs, aceleradores de IA |
| **Type 3** | `CXL.io` + `CXL.mem` | Expansores e pools de memória gerenciados diretamente pela CPU | Placas de expansão DDR5/GDDR via CXL, gavetas de *memory pooling* |

Do ponto de vista do sistema operacional — por exemplo, no Kernel Linux, que possui um subsistema CXL dedicado — um dispositivo Type 3 pode ser exposto como um nó NUMA sem CPU (*CPU-less NUMA node*). Isso permite que o sistema integre essa memória em camadas (*memory tiering*) e que aplicações a utilizem via `mmap` ou alocadores comuns sem reescrever o código (embora com latência um pouco maior do que a DRAM local ligada diretamente ao soquete).

---

## 4. Evolução: CXL 1.1, CXL 2.0, CXL 3.0 e além

O padrão evoluiu de conexões ponto a ponto para topologias completas em rede (*fabric*):

| Versão | Camada física | Taxa por lane | Principais avanços |
| :--- | :--- | :--- | :--- |
| **CXL 1.0 / 1.1** | PCIe 5.0 | 32 GT/s | Conexão direta ponto a ponto (1 CPU para 1 dispositivo) |
| **CXL 2.0** | PCIe 5.0 | 32 GT/s | Introdução de switches de nível único, *memory pooling* básico e memória persistente |
| **CXL 3.0** | PCIe 6.0 (256B flits) | 64 GT/s | Dobro da taxa de transferência, switches em múltiplos níveis (*fabric* até 4.096 nós), compartilhamento real de memória entre múltiplos hosts, *back-invalidation* e acesso *peer-to-peer* |
| **CXL 4.0** | PCIe 7.0 (256B flits) | 128 GT/s | Dobro da largura de banda sobre o mesmo modelo de *fabric* (após as revisões incrementais 3.1 e 3.2), mantendo retrocompatibilidade |

O marco arquitetural dessa mudança veio no **CXL 3.0** (especificação publicada pelo CXL Consortium em 2022): a memória deixa de ser um recurso preso a uma única máquina, permitindo que um switch CXL conecte dezenas de dispositivos de memória ou aceleradores a um ou mais hosts, alocando e compartilhando regiões de memória sob demanda.

---

## 5. Um exemplo concreto de CXL 3.0: inferência de LLMs sem GPU (CENT)

Um dos usos mais interessantes de CXL 3.0 na pesquisa atual de arquitetura de computadores é combinar expansão de memória com *Processing-in-Memory* (PIM).

Em cenários de geração longa na inferência de Large Language Models (LLMs), até cerca de 98% do tempo pode ser gasto na fase de *decoding* (geração token a token), que é fortemente limitada por banda de memória (*memory-bound*). A arquitetura CENT, proposta no artigo original [*PIM Is All You Need: A CXL-Enabled GPU-Free System for Large Language Model Inference*](https://doi.org/10.1145/3676641.3716267) (Gu et al., ASPLOS '25 — também disponível em [preprint no arXiv](https://arxiv.org/abs/2502.07578)), conecta uma CPU host a 32 dispositivos CXL através de um switch CXL 3.0 de 48 portas. Cada placa adota uma hierarquia PIM-PNM: chips baseados em GDDR6-AiM executam as multiplicações vetor-matriz (`GEMV`) direto nos bancos DRAM, enquanto unidades PNM (*Processing-Near-Memory*) na própria placa tratam operações não-lineares como `Softmax` e `RMSNorm`.

Nessa topologia, o CXL 3.0 viabiliza escalar capacidade (512 GB distribuídos nos 32 dispositivos) e manter o custo da interconexão baixo (no levantamento do artigo, os 32 controladores CXL e o switch de 48 portas somam menos de US$ 872), enquanto cada placa consome cerca de 32,4 W.

Como estudo prático da camada de software dessa proposta, documentei e implementei o [`cent_runtime`](https://github.com/josedercysilva/cent-pim-runtime) — um hardware dispatcher em C++17, C ABI e Python/PyTorch que traduz camadas lineares do Llama-2 7B para a ISA do CENT e gera arquivos `.trace` para o simulador de ciclo exato Ramulator 2.0. Para ver a parte de implementação e os números de simulação em detalhe:

- **Relatório técnico:** [cent_runtime: Runtime C++17 e C ABI para Arquitetura Near-Bank PIM (CENT)](/pt/cent-runtime/) ([versão em inglês](/en/cent-runtime/))
- **Código-fonte:** [`github.com/josedercysilva/cent-pim-runtime`](https://github.com/josedercysilva/cent-pim-runtime)

---

## 6. Resumo

- O CXL não substitui o PCIe fisicamente: ele roda sobre a camada física do PCIe (5.0 a 7.0), adicionando coerência de cache (`CXL.cache`) e acesso cacheável direto à memória (`CXL.mem`).
- Resolve dois problemas de uma vez: expansão e compartilhamento de memória (Type 3 e *pooling* a partir do CXL 2.0/3.0) e integração coerente com aceleradores (Type 1 e Type 2).
- Reduz cópias manuais de dados e viabiliza arquiteturas de data center fora do modelo tradicional CPU + GPU, incluindo bancos de dados em memória e aceleradores Near-Memory / Processing-in-Memory para IA.

---

## Referências e leituras relacionadas

1. **Compute Express Link Consortium (2022).** *Compute Express Link (CXL) Specification, Revision 3.0, Version 1.0*. Beaverton, OR: CXL Consortium. Disponível em: [computeexpresslink.org](https://computeexpresslink.org/)
2. **Gu, Y., Khadem, A., et al. (2025).** *PIM Is All You Need: A CXL-Enabled GPU-Free System for Large Language Model Inference*. ASPLOS '25 (30th ACM International Conference on Architectural Support for Programming Languages and Operating Systems). DOI: [10.1145/3676641.3716267](https://doi.org/10.1145/3676641.3716267) | arXiv: [2502.07578](https://arxiv.org/abs/2502.07578)
3. **Patterson, D. A., & Hennessy, J. L. (2014).** *Computer Organization and Design: The Hardware/Software Interface* (5th ed.), Capítulo 5: *Exploiting Memory Hierarchy*.
