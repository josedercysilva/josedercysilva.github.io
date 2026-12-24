Rodar código customizado dentro do Kernel Linux sempre esbarrou em um dilema clássico de Sistemas Operacionais: ganhar performance executando em modo privilegiado (como o Ring 0 em x86) ou manter isolamento e segurança executando em espaço de usuário (Ring 3).

É exatamente nesse ponto que entram **eBPF** e **XDP**:

- **eBPF** (*originalmente extended Berkeley Packet Filter*) é uma máquina virtual leve (de bytecode) dentro do Kernel Linux que permite anexar programas seguros e compilados via JIT a eventos do sistema (rede, syscalls, tracepoints) sem recompilar o kernel nem carregar módulos de kernel (`LKM`).
- **XDP** (*eXpress Data Path*) é um gancho (*hook*) de rede de alta performance que executa programas eBPF logo na chegada do pacote no driver da placa de rede — antes mesmo de o kernel alocar as estruturas tradicionais da pilha TCP/IP.

Para entender por que isso faz diferença prática, vale comparar as três formas de processar ou filtrar pacotes no Linux.

---

## 1. O dilema clássico: Microkernel vs. Monolítico

Na arquitetura de sistemas operacionais, existem dois extremos conhecidos:

- **Microkernel:** isola drivers e serviços em espaço de usuário. Uma falha em um componente não derruba o sistema inteiro, mas a comunicação entre processos (IPC) e as trocas de contexto cobram um preço em latência e throughput.
- **Kernel monolítico (como o Linux):** mantém drivers, pilha de rede e subsistemas no mesmo espaço privilegiado (Ring 0). A execução é rápida, mas qualquer código ali tem acesso total à memória do kernel.

O desafio em redes de alto volume — como firewalls, balanceadores de carga e mitigação de ataques DDoS — é obter a velocidade do Ring 0 sem abrir mão da estabilidade do sistema.

---

## 2. O caminho padrão: Netfilter / `iptables` (e o custo do `sk_buff`)

No fluxo tradicional de rede do Linux, os pacotes passam pela pilha do kernel e pelos ganchos do Netfilter (`iptables` / `nftables`):

![Fluxo tradicional de pacotes no Linux via Netfilter (iptables/nftables) e o custo de alocação do sk_buff antes do descarte](img/fluxo_netfilter_skbuff.svg)

O gargalo aqui aparece quando o objetivo é descartar grandes volumes de tráfego indesejado. Antes mesmo de uma regra do `iptables` ou `nftables` decidir bloquear um pacote — seja em `INPUT` ou logo na entrada em `PREROUTING` —, o kernel já precisou alocar e preencher a estrutura `sk_buff` (o descritor interno de pacotes do Linux) e iniciar o percurso na pilha de rede.

Em cenários normais isso passa despercebido, mas sob rajadas intensas de pacotes (como um ataque DoS/DDoS), gastar ciclos de CPU e memória alocando `sk_buff` apenas para jogar o pacote fora rapidamente satura a máquina.

---

## 3. A abordagem tradicional no Ring 0: Módulos de Kernel (LKM)

O Linux permite estender o kernel carregando módulos escritos em C (LKM — *Loadable Kernel Modules*), que continuam sendo a base de drivers e subsistemas do sistema operacional.

![Fluxo de processamento de pacotes em Módulo de Kernel (LKM) rodando em Ring 0 sem sandbox e risco de Kernel Panic](img/fluxo_lkm_ring0.svg)

Para tarefas dinâmicas de filtragem ou observabilidade, porém, escrever um LKM cobra dois preços altos:

- **Ausência de sandbox:** um erro de ponteiro, acesso fora dos limites ou condição de corrida no Ring 0 pode corromper memória do kernel e derrubar o servidor inteiro (*Kernel Panic*).
- **Acoplamento e manutenção:** módulos dependem das estruturas internas da versão do kernel em uso (sem garantia de ABI interna estável), exigindo manutenção constante em atualizações.

---

## 4. Onde entram eBPF e XDP

Sem mudar a arquitetura monolítica do Linux, o modelo com eBPF + XDP entrega um meio-termo prático para extensões no kernel: velocidade de código nativo no Ring 0 com verificação estática antes da execução.

![Fluxo eBPF e XDP com Verificador Estático, compilação JIT e descarte imediato via XDP_DROP antes da alocação do sk_buff](img/fluxo_ebpf_xdp.svg)

Dois mecanismos explicam o ganho:

1. **Segurança via Verificador Estático + JIT:** antes de o bytecode eBPF ser aceito pelo kernel, o Verificador analisa estaticamente os caminhos de execução — garantindo que o programa termina (sem loops infinitos), só acessa regiões de memória válidas dentro dos limites checados e só chama funções auxiliares (*helpers* / `kfuncs`) autorizadas. Uma vez aprovado, o compilador JIT traduz o bytecode para instruções nativas da CPU.
2. **Processamento antecipado via XDP:** no modo `Native` (suportado pelo driver da placa de rede) ou `Offloaded` (executado na própria NIC), o programa eBPF inspeciona o buffer bruto do pacote na recepção antes da alocação do `sk_buff`. Se o pacote for descartado com `XDP_DROP`, ele morre ali mesmo, economizando memória e ciclos da pilha TCP/IP. Se for legítimo, `XDP_PASS` entrega o pacote ao caminho normal do kernel (também existem ações como `XDP_TX` e `XDP_REDIRECT` para reenvio rápido). *(Em drivers sem suporte nativo, existe ainda o modo Generic, que roda após o `sk_buff` apenas como fallback para testes.)*

---

## 5. Resumo comparativo

| Abordagem | Onde executa | Aloca `sk_buff` antes do filtro? | Isolamento / Segurança | Uso típico |
| :--- | :--- | :---: | :--- | :--- |
| Netfilter (`iptables`/`nftables`) | Pilha de rede do kernel | Sim | Alto (regras declarativas gerenciadas pelo kernel) | Firewall geral, NAT, roteamento comum |
| Módulo de Kernel (LKM) | Ring 0 (C nativo) | Depende do ponto de gancho | Nenhum (erro de memória pode causar *Kernel Panic*) | Drivers de hardware e subsistemas estruturais |
| eBPF + XDP (Native) | Driver da NIC (bytecode verificado + JIT) | Não | Sandbox validada pelo Verificador estático | Mitigação de DDoS, balanceadores L4, filtragem de alta taxa |

---

## Conclusão

O eBPF não substitui completamente `iptables`/`nftables` nem elimina módulos de kernel — cada camada continua tendo seu papel. O que ele muda é a fronteira do que é viável fazer dentro do Linux em produção: executar lógica programável direto no caminho crítico de chegada dos pacotes, antes mesmo do `sk_buff`, sem expor o servidor ao risco de um código C sem rede de proteção rodando no Ring 0.

---

## Leitura relacionada

- [O que é CXL (Compute Express Link)? Como funciona em cima do PCIe e o que muda com o CXL 3.0](/pt/cxl-compute-express-link/)
- [O que é Processamento em Memória (PIM)? Por que não é colocar uma CPU dentro da RAM](/pt/processing-in-memory-pim/)
