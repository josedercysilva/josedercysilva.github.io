Ao ouvir o termo "Processamento em Memória" (*Processing-in-Memory*, ou **PIM**), a primeira imagem que costuma vir à cabeça é a de um pente de RAM com um processador completo dentro — algo como um núcleo x86 ou ARM embutido nos chips de memória.

Na prática, não é isso que PIM faz. E também não se trata de *in-memory computing* em software ou bancos de dados (como Redis, Apache Spark ou SAP HANA, que mantêm os dados na RAM em vez do disco). Em arquitetura de computadores, PIM significa adicionar unidades de cálculo simples e altamente paralelas próximas aos bancos de memória, para executar operações limitadas por largura de banda onde o dado já está armazenado — deixando o controle complexo na CPU hospedeira.

---

## 1. Por que não colocar uma CPU completa dentro da DRAM?

Na engenharia de hardware, fundir uma CPU tradicional dentro de uma pastilha de DRAM esbarra em três limites físicos:

- **Processos de fabricação opostos:** chips de DRAM são otimizados para densidade de capacitores e baixa fuga de corrente (poucas camadas de metal e transistores mais lentos). Já uma CPU exige muitas camadas metálicas de interconexão e transistores de chaveamento rápido. Misturar os dois no mesmo processo encarece o silício e piora ambos os lados.
- **Calor e retenção de carga:** uma CPU completa dissipa muita potência térmica. Aquecer a DRAM acelera a perda de carga elétrica nos capacitores, exigindo ciclos de *refresh* mais frequentes e reduzindo a estabilidade e a capacidade útil do chip.
- **Área desperdiçada:** boa parte de um processador de uso geral vai para lógica de controle, decodificadores complexos, predição de desvios e hierarquia de cache — estruturas que fazem pouco sentido dentro de um banco de memória voltado a operações regulares em massa.

---

## 2. O problema que o PIM tenta resolver: o Memory Wall

Na arquitetura clássica (von Neumann), dados e processamento ficam fisicamente separados. Para somar ou multiplicar valores, a CPU ou GPU precisa buscá-los na memória externa, atravessando pinos de I/O, trilhas na placa e controladores de memória.

Quando a computação tem muito reuso de dados (como multiplicar duas matrizes grandes, onde o mesmo valor é reutilizado dezenas de vezes nos registradores e caches), esse custo de transporte se dilui — o gargalo é o poder de cálculo (*compute-bound*).

O problema aparece em operações com baixo reuso, como uma multiplicação matriz-vetor (`GEMV`), em que cada peso da matriz é lido da memória, usado uma única vez e descartado. Nesse cenário (*memory-bound*), as unidades de cálculo ficam ociosas esperando dados chegarem, e grande parte do tempo e da energia do sistema é gasta apenas movendo bits entre a memória e o processador.

O PIM inverte essa lógica: em vez de puxar matrizes inteiras pelo barramento externo até o processador, mantém os dados estacionários na memória e aproxima blocos aritméticos enxutos (como multiplicadores-acumuladores, `MAC`, ou pequenas ULAs) dos bancos internos. Como vários bancos dentro do chip podem operar em paralelo sem passar pelo gargalo dos pinos externos, a largura de banda efetiva cresce em ordens de grandeza e o transporte de dados cai drasticamente.

---

## 3. Os três níveis reais de PIM

Na literatura e nos protótipos da indústria, "processar na memória" aparece em um espectro de proximidade física:

| Categoria | Onde fica a lógica | Papel típico |
| :--- | :--- | :--- |
| **PUM** (*Processing-Using-Memory*) | Nas próprias células e *bitlines* da DRAM/SRAM, operando bit a bit (operações lógicas e somas seriais) sem circuitos aritméticos dedicados | Paralelismo extremo dentro da matriz de células; programação restrita e muito próxima do nível elétrico |
| **Near-Bank PIM** | Unidades aritméticas enxutas (`MAC`/ULA) ou pequenos núcleos simples acoplados diretamente a cada banco de memória | Produtos internos e operações vetoriais paralelas diretamente sobre os dados do banco (ex.: HBM-PIM, GDDR6-AiM, UPMEM) |
| **PNM** (*Processing-Near-Memory*) | No controlador de memória, no *buffer* do módulo ou no switch/dispositivo de expansão (como CXL), usando lógica CMOS convencional fora da pastilha DRAM | Agregação de resultados parciais vindos dos bancos, funções auxiliares e coordenação com o host |

---

## 4. Como funciona na prática: a divisão híbrida com a CPU

Como o PIM não substitui um processador de uso geral, ele opera em parceria com a CPU hospedeira. O sistema separa o que exige controle complexo ou alto reuso em cache do que é puro gargalo de banda de memória:

```text
┌──────────────────────────────────────────────────────────────────────────┐
│ HOST CPU (Sistema Operacional, Controle Complexo e Operações Densas)     │
│  • Executa o SO, fluxo irregular, desvios e bibliotecas de alto nível    │
│  • Executa operações Compute-Bound (alto reuso em cache/registradores)   │
└──────────────────────────────────┬───────────────────────────────────────┘
                                   │ Barramento Externo (DDR / CXL)
                                   │ Trafegam comandos + vetor de entrada
                                   ▼ (a matriz de pesos permanece fixa)
┌──────────────────────────────────────────────────────────────────────────┐
│ SUBSISTEMA PIM                                                           │
│  • [PNM / Controlador]: Recebe comandos, agrega reduções e funções aux.  │
│  • [Banco 0]: Bloco de pesos W_0 + [MAC] ──┐                             │
│  • [Banco 1]: Bloco de pesos W_1 + [MAC] ──┼──► Cálculo paralelo in-situ │
│  • [Banco 2]: Bloco de pesos W_2 + [MAC] ──┤    na banda interna         │
│  • [Banco N]: Bloco de pesos W_N + [MAC] ──┘                             │
└──────────────────────────────────────────────────────────────────────────┘
```

Um exemplo atual dessa divisão aparece na inferência de *Large Language Models* (LLMs):

- **Na fase de *prefill*** (processamento do prompt de entrada), vários tokens são processados juntos por meio de multiplicações matriz-matriz (`GEMM`). Há alto reuso dos pesos em cache/registradores, cenário *compute-bound* em que GPUs tradicionais brilham.
- **Na fase de *decoding*** (geração de um token por vez), o cálculo vira uma multiplicação matriz-vetor (`GEMV`). Quase todos os pesos do modelo precisam ser lidos da memória para produzir um único token. Esse é exatamente o tipo de carga *memory-bound* em que arquiteturas PIM + PNM ganham vantagem.

---

## 5. O desafio que ainda trava a adoção: software

O hardware de PIM já existe em diferentes formas — de memórias empilhadas e dispositivos baseados em CXL até protótipos acadêmicos em FPGA. O grande obstáculo hoje não é apenas fabricar os bancos com unidades `MAC`, mas integrá-los ao restante da pilha:

- **Sistema operacional:** como expor memória capaz de computar na hierarquia do kernel (entre RAM convencional e dispositivos externos), lidando com alocação, migração de páginas e coerência de cache.
- **Compiladores e runtimes:** como decidir automaticamente quais operações compensa enviar ao PIM (quando o ganho de banda supera o custo de coordenação) e quais devem permanecer na CPU ou GPU.

---

## Resumo

PIM não é um PC dentro da memória RAM nem um substituto universal para CPUs e GPUs. É uma resposta arquitetural para cargas *memory-bound*: em vez de gastar tempo e energia movendo grandes volumes de dados por barramentos estreitos, leva operações simples para perto dos bancos onde esses dados já vivem.

*Para um exemplo concreto de como PIM se conecta à expansão de memória via [CXL 3.0](/pt/cxl-compute-express-link/) — e como estruturar um runtime em C++/Python sobre essa arquitetura com código e métricas — confira o relatório técnico completo: [cent_runtime: Runtime C++17 e C ABI para Arquitetura Near-Bank PIM (CENT)](/pt/cent-runtime/).*

---

## Leitura relacionada

- [O que é CXL (Compute Express Link)? Como funciona em cima do PCIe e o que muda com o CXL 3.0](/pt/cxl-compute-express-link/)
- [cent_runtime: Runtime C++17 e C ABI para Arquitetura Near-Bank PIM (CENT)](/pt/cent-runtime/)
