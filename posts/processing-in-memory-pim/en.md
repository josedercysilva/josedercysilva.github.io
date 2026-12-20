When people hear "Processing-in-Memory" (**PIM**), the first mental image is usually a stick of RAM with a full general-purpose processor tucked inside — an x86 or ARM core embedded right into the memory chips.

In practice, that is not what PIM is. Also, this is not about *in-memory computing* in software and databases (such as Redis, Apache Spark, or SAP HANA, which keep data in RAM instead of on disk). In computer architecture, PIM means adding simple, highly parallel compute units close to the memory banks so that bandwidth-limited operations run where the data already lives — while complex control stays on the host CPU.

---

## 1. Why not put a full CPU inside DRAM?

From a hardware engineering standpoint, merging a traditional CPU into a DRAM die runs into three physical constraints:

- **Incompatible manufacturing processes:** DRAM chips are optimized for high capacitor density and minimal leakage (few metal layers and slower transistors). CPUs require many metal interconnect layers and fast-switching transistors. Combining both on the same process raises cost and hurts both density and logic speed.
- **Thermal budget and data retention:** a full CPU dissipates substantial heat. Heating a DRAM die accelerates charge leakage in its capacitors, forcing more frequent refresh cycles and hurting stability and usable capacity.
- **Wasted silicon area:** a large portion of a general-purpose processor goes to control logic, complex instruction decoders, branch predictors, and deep cache hierarchies — structures that make little sense inside a memory bank meant for regular, data-parallel operations.

---

## 2. The problem PIM solves: the Memory Wall

In the classical von Neumann architecture, data storage and computation are physically separated. To add or multiply values, a CPU or GPU has to pull them from external memory across I/O pins, board traces, and memory controllers.

When a workload has high data reuse (such as multiplying two large matrices, where each loaded value is reused many times in registers and caches), data movement cost is amortized — the bottleneck is raw arithmetic throughput (*compute-bound*).

The bottleneck flips in workloads with low reuse, such as matrix-vector multiplication (`GEMV`), where each weight is read from memory, used once, and discarded. In this *memory-bound* regime, compute units sit idle waiting for data, and a large share of total time and energy is spent just moving bits back and forth between memory and the processor.

PIM flips that model: instead of hauling entire matrices across an external bus to the processor, it keeps weights stationary in memory and places lean arithmetic blocks (such as multiply-accumulate units, `MAC`, or small ALUs) next to the internal memory banks. Because many internal banks can operate in parallel without crossing the narrow external pin interface, effective bandwidth scales dramatically while data movement drops.

---

## 3. The three real levels of PIM

In academic literature and industry prototypes, "computing in memory" spans a spectrum of physical proximity:

| Category | Where the logic sits | Typical role |
| :--- | :--- | :--- |
| **PUM** (*Processing-Using-Memory*) | Inside the DRAM/SRAM cells and bitlines themselves, performing bitwise logic and bit-serial operations without dedicated arithmetic units | Massive parallelism inside the cell array; restrictive programming model very close to circuit/analog behavior |
| **Near-Bank PIM** | Lean arithmetic units (`MAC`/ALU) or small simple cores placed directly alongside each memory bank | Parallel dot products and vector operations directly over bank-local data (e.g., HBM-PIM, GDDR6-AiM, UPMEM) |
| **PNM** (*Processing-Near-Memory*) | In the memory controller, module buffer, or expansion switch/device (such as CXL), built on standard CMOS logic outside the DRAM die | Aggregating partial results from PIM banks, running auxiliary non-linear functions, and coordinating with the host |

---

## 4. How it works in practice: the hybrid split with the host CPU

Because PIM does not replace a general-purpose processor, it operates alongside a host CPU. The system divides work between tasks that need complex control or heavy cache reuse and tasks bottlenecked by memory bandwidth:

```text
┌──────────────────────────────────────────────────────────────────────────┐
│ HOST CPU (OS, Complex Control, and Dense Compute)                        │
│  • Runs the OS, irregular control flow, branches, and high-level libs    │
│  • Runs compute-bound operations (high cache and register reuse)         │
└───────────────────────────────────┬──────────────────────────────────────┘
                                    │ External Bus (DDR / CXL)
                                    │ Sends commands + input vector
                                    ▼ (weight matrix stays stationary)
┌──────────────────────────────────────────────────────────────────────────┐
│ PIM SUBSYSTEM                                                            │
│  • [PNM / Controller]: Receives commands, aggregates partial results     │
│  • [Bank 0]: Weight block W_0 + [MAC] ──┐                                │
│  • [Bank 1]: Weight block W_1 + [MAC] ──┼──► Parallel in-situ compute    │
│  • [Bank 2]: Weight block W_2 + [MAC] ──┤    at internal bank bandwidth  │
│  • [Bank N]: Weight block W_N + [MAC] ──┘                                │
└──────────────────────────────────────────────────────────────────────────┘
```

A concrete modern example of this split is Large Language Model (LLM) inference:

- **During *prefill*** (processing the input prompt), many tokens are processed together as matrix-matrix multiplications (`GEMM`). Weights are heavily reused in registers and caches, making it *compute-bound* — the regime where traditional GPUs excel.
- **During *decoding*** (generating one token at a time), the math turns into matrix-vector multiplications (`GEMV`). Almost all model weights have to be read from memory to produce a single token. That is precisely the *memory-bound* regime where PIM + PNM architectures have a structural advantage.

---

## 5. What still holds adoption back: the software stack

PIM hardware already exists in several forms — from stacked memory and CXL-attached devices to academic FPGA prototypes. The hardest remaining hurdle is not just placing `MAC` units near memory banks, but integrating them cleanly into the software stack:

- **Operating system:** exposing compute-capable memory in the kernel memory hierarchy (between standard RAM and external devices) while handling allocation, page migration, and cache coherence.
- **Compilers and runtimes:** automatically deciding which operations are worth offloading to PIM (when the bandwidth gain outweighs coordination overhead) and which should remain on the CPU or GPU.

---

## Summary

PIM is neither a PC inside RAM nor a drop-in replacement for CPUs and GPUs. It is an architectural answer to *memory-bound* workloads: instead of spending time and energy moving large volumes of data across narrow buses, it moves simple arithmetic close to the banks where that data already sits.

*For a concrete example of pairing PIM with [CXL 3.0](/en/cxl-compute-express-link/) memory expansion — and structuring a C++/Python runtime around that architecture with code and measurements — read the full technical report: [cent_runtime: C++17 Runtime and C ABI for the CENT Near-Bank PIM Architecture](/en/cent-runtime/).*

---

## Related reading

- [What Is CXL (Compute Express Link)? How It Works Over PCIe and What Changes with CXL 3.0](/en/cxl-compute-express-link/)
- [cent_runtime: C++17 Runtime and C ABI for the CENT Near-Bank PIM Architecture](/en/cent-runtime/)
