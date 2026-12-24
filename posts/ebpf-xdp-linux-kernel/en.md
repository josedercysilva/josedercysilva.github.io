Running custom code inside the Linux Kernel has always run into a classic Operating Systems dilemma: gain performance by executing in privileged mode (such as Ring 0 on x86) or preserve isolation and safety by running in user space (Ring 3).

That is precisely where **eBPF** and **XDP** come in:

- **eBPF** (*originally extended Berkeley Packet Filter*) is a lightweight bytecode virtual machine inside the Linux Kernel that lets you attach verified, JIT-compiled programs to system events (networking, syscalls, tracepoints) without recompiling the kernel or loading kernel modules (`LKM`).
- **XDP** (*eXpress Data Path*) is a high-performance networking hook that runs eBPF programs right as a packet arrives at the network interface driver — before the kernel even allocates the traditional TCP/IP stack structures.

To see why this matters in practice, it helps to compare the three main ways to process or filter packets on Linux.

---

## 1. The classic dilemma: Microkernel vs. Monolithic

In operating system design, there are two well-known extremes:

- **Microkernel:** isolates drivers and services in user space. A fault in one component does not bring down the entire system, but inter-process communication (IPC) and context switches impose a cost in latency and throughput.
- **Monolithic kernel (such as Linux):** keeps drivers, the networking stack, and core subsystems in the same privileged address space (Ring 0). Execution is fast, but any code running there has full access to kernel memory.

The challenge in high-volume networking — such as firewalls, load balancers, and DDoS mitigation — is achieving Ring 0 speed without sacrificing system stability.

---

## 2. The default path: Netfilter / `iptables` (and the cost of `sk_buff`)

In the traditional Linux networking path, packets traverse the kernel stack and Netfilter hooks (`iptables` / `nftables`):

![Traditional Linux packet path through Netfilter (iptables/nftables) and the cost of sk_buff allocation before dropping](img/en/netfilter_skbuff_flow.svg)

The bottleneck appears when the goal is to drop large volumes of unwanted traffic. Before an `iptables` or `nftables` rule even decides to block a packet — whether in `INPUT` or right at `PREROUTING` — the kernel has already had to allocate and populate the `sk_buff` structure (Linux's internal packet descriptor) and start walking the networking stack.

Under normal traffic this goes unnoticed, but under heavy packet bursts (such as a DoS/DDoS attack), spending CPU cycles and memory allocating `sk_buff` just to throw the packet away quickly saturates the machine.

---

## 3. The traditional Ring 0 approach: Kernel Modules (LKM)

Linux allows extending the kernel by loading modules written in C (LKM — *Loadable Kernel Modules*), which remain the foundation for device drivers and core OS subsystems.

![Packet processing path inside a Loadable Kernel Module (LKM) running in Ring 0 without sandboxing and the Kernel Panic risk](img/en/lkm_ring0_flow.svg)

For dynamic filtering or observability tasks, however, writing an LKM carries two steep costs:

- **No sandbox:** a pointer bug, out-of-bounds access, or race condition in Ring 0 can corrupt kernel memory and crash the entire server (*Kernel Panic*).
- **Tight coupling and maintenance:** modules depend on the internal data structures of the running kernel version (with no stable internal ABI guarantee), requiring ongoing maintenance across kernel updates.

---

## 4. Where eBPF and XDP fit in

Without changing Linux's monolithic architecture, the eBPF + XDP model offers a practical middle ground for kernel extensions: native Ring 0 execution speed with static verification before the program is allowed to run.

![eBPF and XDP pipeline with the Static Verifier, JIT compilation, and immediate XDP_DROP before sk_buff allocation](img/en/ebpf_xdp_flow.svg)

Two mechanisms explain the gain:

1. **Safety via Static Verifier + JIT:** before eBPF bytecode is accepted by the kernel, the Verifier statically analyzes all execution paths — guaranteeing that the program terminates (no unbounded loops), only accesses valid memory within checked bounds, and only calls authorized helper functions (`helpers` / `kfuncs`). Once approved, the JIT compiler translates the bytecode into native CPU instructions.
2. **Early processing via XDP:** in `Native` mode (supported by the NIC driver) or `Offloaded` mode (executed on the NIC itself), the eBPF program inspects the raw packet buffer on reception before `sk_buff` allocation. If the packet is dropped with `XDP_DROP`, it is discarded right there, saving memory and TCP/IP stack cycles. If legitimate, `XDP_PASS` hands the packet off to the normal kernel path (actions like `XDP_TX` and `XDP_REDIRECT` also exist for fast forwarding). *(On drivers without native support, a Generic mode runs after `sk_buff` as a testing fallback.)*

---

## 5. Comparative summary

| Approach | Where it runs | Allocates `sk_buff` before filtering? | Isolation / Safety | Typical use case |
| :--- | :--- | :---: | :--- | :--- |
| Netfilter (`iptables`/`nftables`) | Kernel networking stack | Yes | High (declarative rules managed by the kernel) | General firewalling, NAT, standard routing |
| Kernel Module (LKM) | Ring 0 (native C) | Depends on hook point | None (memory bug can trigger *Kernel Panic*) | Hardware drivers and structural subsystems |
| eBPF + XDP (Native) | NIC driver (verified bytecode + JIT) | No | Sandbox enforced by the Static Verifier | DDoS mitigation, L4 load balancers, high-rate filtering |

---

## Conclusion

eBPF does not completely replace `iptables`/`nftables`, nor does it eliminate kernel modules — each layer still has its place. What it changes is the boundary of what is practical to run inside Linux in production: executing programmable logic directly on the critical packet-arrival path, before `sk_buff` is even allocated, without exposing the server to unprotected C code running in Ring 0.

---

## Related reading

- [What Is CXL (Compute Express Link)? How It Works Over PCIe and What Changes with CXL 3.0](/en/cxl-compute-express-link/)
- [What Is Processing-in-Memory (PIM)? Why It Is Not Putting a CPU Inside RAM](/en/processing-in-memory-pim/)
