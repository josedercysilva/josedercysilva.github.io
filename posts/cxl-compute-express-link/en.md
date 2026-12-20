**CXL (Compute Express Link)** is an open, high-speed, low-latency interconnect standard built on top of the PCI Express (PCIe) physical layer. It was designed to allow CPUs, accelerators, and memory expansion modules to share memory with hardware cache coherency—something traditional PCIe does not natively provide.

In practice, CXL addresses one of the longest-standing bottlenecks in modern server architecture: the physical limit on how much RAM (and bandwidth) can be attached directly to a CPU's pins.

---

## 1. Why Traditional PCIe Isn't Enough

In a conventional server, each CPU has a fixed number of DDR memory channels (the DIMM slots on the motherboard). As core counts grow or workloads demand hundreds of gigabytes of RAM (such as in-memory databases or LLM inference), three bottlenecks emerge:

- **Per-socket capacity and bandwidth limits:** you cannot simply add more DDR channels without drastically increasing CPU cost and pin count.
- **Isolated accelerator memory:** devices attached over traditional PCIe (such as GPUs and FPGAs) operate in a separate memory address space from the host. To exchange data at high throughput, software must explicitly manage DMA transfers between CPU RAM and device memory, with no automatic hardware cache coherency.
- **Stranded memory:** in data centers, a server often runs out of available CPU cores while still having tens of gigabytes of free RAM that other nodes cannot access.

CXL reuses the electrical and mechanical infrastructure of PCIe, but replaces the rigid I/O model with a protocol suite capable of treating remote memory as a cache-coherent part of the system.

---

## 2. How CXL Works: The Three Subprotocols

The CXL specification defines three subprotocols multiplexed over the same physical PCIe link:

| Subprotocol | Primary Function | How It Works in Practice |
| :--- | :--- | :--- |
| `CXL.io` | Discovery, configuration, interrupts, and traditional I/O | Functionally equivalent to standard PCIe; mandatory across all CXL devices |
| `CXL.cache` | Coherent device access to host memory | Allows an accelerator to cache copies of CPU RAM data without breaking coherency |
| `CXL.mem` | Coherent CPU access to device memory | Allows the CPU to access and cache memory on a CXL board directly using `load`/`store` instructions (*Write-Back* semantics, no DMA required) |

The key architectural leap lies in `CXL.mem` and `CXL.cache`: unlike conventional MMIO over PCIe (uncacheable or *Write-Combining*), the controller maps device memory into the host's cacheable address space and maintains hardware coherency between processor caches and attached memory.

```text
+---------------------------+        PCIe Bus (5.0 / 6.0)          +---------------------------+
|         Host CPU          | <======== CXL.io (control / DMA) ===> |        CXL Device         |
|    (Caches + Local RAM)   | <====== CXL.cache (dev -> host RAM) > |  (Accelerator or Memory)  |
|                           | <====== CXL.mem (host -> dev RAM) ==> |                           |
+---------------------------+                                      +---------------------------+
```

---

## 3. The 3 CXL Device Types (Type 1, Type 2, and Type 3)

Not every device needs to implement all three subprotocols. Consequently, the specification groups hardware into three categories:

| Type | Subprotocols | Role | Typical Examples |
| :--- | :--- | :--- | :--- |
| **Type 1** | `CXL.io` + `CXL.cache` | Accelerators without host-exposed local memory that need coherent access to CPU RAM | SmartNICs, networking or compression accelerators |
| **Type 2** | `CXL.io` + `CXL.cache` + `CXL.mem` | Accelerators with their own local memory and bidirectional coherency with the host | GPUs, FPGAs, AI accelerators |
| **Type 3** | `CXL.io` + `CXL.mem` | Memory expanders and memory pools managed directly by the CPU | CXL DDR5/GDDR memory expansion boards, *memory pooling* drawers |

From the operating system's perspective—for instance, in the Linux kernel, which includes a dedicated CXL subsystem—a Type 3 device can be exposed as a **CPU-less NUMA node**. This lets the OS integrate that memory into *memory tiering* layers and allows applications to use it via `mmap` or standard allocators without rewriting code (albeit at slightly higher latency than local socket-attached DRAM).

---

## 4. Evolution: CXL 1.1, CXL 2.0, CXL 3.0, and Beyond

The standard has evolved from simple point-to-point links to full switched fabrics:

| Version | Physical Layer | Per-Lane Rate | Key Advances |
| :--- | :--- | :--- | :--- |
| **CXL 1.0 / 1.1** | PCIe 5.0 | 32 GT/s | Direct point-to-point connection (1 CPU to 1 device) |
| **CXL 2.0** | PCIe 5.0 | 32 GT/s | Introduction of single-level switches, basic *memory pooling*, and persistent memory support |
| **CXL 3.0** | PCIe 6.0 (256B flits) | 64 GT/s | Double the transfer rate, multi-level switches (*fabric* up to 4,096 nodes), true multi-host memory sharing, *back-invalidation*, and *peer-to-peer* access |
| **CXL 4.0** | PCIe 7.0 (256B flits) | 128 GT/s | Double the bandwidth over the same fabric architecture (following incremental 3.1 and 3.2 revisions), preserving backward compatibility |

The architectural turning point arrived with **CXL 3.0** (published by the CXL Consortium in 2022): memory is no longer trapped inside a single machine, allowing a CXL switch to connect dozens of memory devices or accelerators to one or more hosts while allocating and sharing memory regions on demand.

---

## 5. A Concrete CXL 3.0 Example: GPU-Free LLM Inference (CENT)

One of the most compelling uses of CXL 3.0 in current computer architecture research is combining memory expansion with *Processing-in-Memory* (PIM).

In long-generation Large Language Model (LLM) inference workloads, up to ~98% of runtime can be spent in the *decoding* phase (token-by-token generation), which is heavily *memory-bound*. The CENT architecture, proposed in [*PIM Is All You Need: A CXL-Enabled GPU-Free System for Large Language Model Inference*](https://doi.org/10.1145/3676641.3716267) (Gu et al., ASPLOS '25—also available as an [arXiv preprint](https://arxiv.org/abs/2502.07578)), connects a host CPU to 32 CXL devices through a 48-port CXL 3.0 switch. Each board uses a PIM-PNM hierarchy: GDDR6-AiM chips execute vector-matrix multiplications (`GEMV`) directly inside the DRAM banks, while on-board PNM (*Processing-Near-Memory*) units handle non-linear operations such as `Softmax` and `RMSNorm`.

In this topology, CXL 3.0 makes it possible to scale capacity (512 GB distributed across 32 devices) while keeping interconnect cost low (in the paper's cost breakdown, the 32 CXL controllers and 48-port switch total under $872), with each board drawing roughly 32.4 W.

As a hands-on study of the software stack behind this design, I documented and implemented [`cent_runtime`](https://github.com/josedercysilva/cent-pim-runtime)—a hardware dispatcher in C++17, C ABI, and Python/PyTorch that lowers Llama-2 7B linear layers to the CENT ISA and emits `.trace` files for the cycle-accurate Ramulator 2.0 simulator. If you want to explore the implementation details and simulation numbers:

- **Technical report:** [cent_runtime: C++17 Runtime and C ABI for the CENT Near-Bank PIM Architecture](/en/cent-runtime/) ([also available in Portuguese](/pt/cent-runtime/))
- **Source code:** [`github.com/josedercysilva/cent-pim-runtime`](https://github.com/josedercysilva/cent-pim-runtime)

---

## 6. Summary

- CXL does not physically replace PCIe: it runs over the PCIe physical layer (5.0 through 7.0), adding hardware cache coherency (`CXL.cache`) and direct cacheable memory access (`CXL.mem`).
- It solves two problems at once: memory expansion and sharing (Type 3 and *pooling* starting in CXL 2.0/3.0) and coherent accelerator integration (Type 1 and Type 2).
- It eliminates manual data copies and enables data center architectures beyond the traditional CPU + GPU model, including in-memory databases and Near-Memory / Processing-in-Memory AI accelerators.

---

## References and Related Reading

1. **Compute Express Link Consortium (2022).** *Compute Express Link (CXL) Specification, Revision 3.0, Version 1.0*. Beaverton, OR: CXL Consortium. Available at: [computeexpresslink.org](https://computeexpresslink.org/)
2. **Gu, Y., Khadem, A., et al. (2025).** *PIM Is All You Need: A CXL-Enabled GPU-Free System for Large Language Model Inference*. ASPLOS '25 (30th ACM International Conference on Architectural Support for Programming Languages and Operating Systems). DOI: [10.1145/3676641.3716267](https://doi.org/10.1145/3676641.3716267) | arXiv: [2502.07578](https://arxiv.org/abs/2502.07578)
3. **Patterson, D. A., & Hennessy, J. L. (2014).** *Computer Organization and Design: The Hardware/Software Interface* (5th ed.), Chapter 5: *Exploiting Memory Hierarchy*.
