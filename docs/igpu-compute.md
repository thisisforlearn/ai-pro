# Appendix: iGPU-first high-performance compute

**Treat the integrated GPU as a serious accelerator.** Never assume "iGPU =
weak" before investigating the algorithm, memory use, parallelisation, and
the actual device. Do not silently fall back to CPU or software rendering;
if CPU execution is genuinely right, say so with profiled evidence.

Reference machine (verify on yours — examples, not guarantees): Intel Core
i5-1335U (10 cores / 12 threads, AVX2, no AVX-512) with Intel Iris Xe
(Gen 12.2 / Xe-LP, 80 EUs), dual-channel shared RAM.

## Hardware first — prove the real GPU ran it

1. Enumerate adapters and **assert** the target, in code, failing the run
   otherwise. Vulkan: `physicalDeviceType != VK_PHYSICAL_DEVICE_TYPE_CPU`.
   wgpu in Rust: `adapter.get_info().device_type != DeviceType::Cpu` with
   `force_fallback_adapter: false` requested. wgpu in
   JavaScript/WebGPU: `GPUAdapterInfo` has **no** `deviceType` field — do
   not assert on one; instead log `adapter.info` (vendor, architecture,
   description) in every run and fail if it matches known software
   adapters (SwiftShader, llvmpipe, Mesa software rasterizer), and never
   request a fallback adapter. `vulkaninfo` is inventory only — it proves
   nothing about which device executed the workload.
2. Log in every run/PR: device name, driver version, backend
   (Vulkan/DX12/…), and submit a known buffer, read it back, and verify.
3. Keep the CPU for orchestration; put data-parallel kernels (Monte Carlo,
   matrix/vector ops, image processing, search, statistics) on the GPU.

## Design for measured performance

- **Tune, don't guess:** benchmark several workgroup sizes, batch/dispatch
  tilings, and memory layouts on the real device; keep the fastest
  *correct* one — "correct" means within a **stated tolerance** of a CPU
  reference, with reduction order (or its tolerance) invariant across
  candidate workgroup sizes. Discard warmup dispatches; ≥30 timed
  repetitions; report median and spread; state AC power and, if available,
  temperature/clocks (U-series parts throttle — a single timing is noise).
- **Memory:** first check host-visible coherent allocations (Vulkan
  `HOST_VISIBLE|HOST_COHERENT`, wgpu mapped buffers) and benchmark zero-copy
  against staged copies — on shared-memory iGPUs staging can be pure
  overhead. Reuse buffers/pipelines/staging; stream in chunks; aggregate on
  the GPU and read back only compact results. Host RAM and GPU allocations
  compete for the same pool — measure both sides before trading throughput
  for footprint.
- **Overlap only with a stated scheme:** per-batch double buffering, one
  fence per batch, completion polled on the fence. Extra submissions on a
  single queue do not by themselves overlap transfer with compute.
- **Algorithm first:** remove redundant math/iterations/intermediate data
  before blaming hardware. Closed-form shortcuts only when they preserve
  the requested semantics (terminal-only sampling is fine for terminal-only
  questions, never for path-dependent ones).

## Random numbers: disjoint streams by construction

Use **Philox4x32-10** (counter-based; gap-safe on WGSL-class targets —
Philox4x64 needs 64-bit multiplies, and mulhi must be emulated with 16-bit
limbs where the API lacks it) with an injective layout, e.g.:

```
counter128 = (uint128(stream_id) << 64) | draw_block
key        = run_seed
assert draw_block < 2^64        # per-stream counter budget, enforced
```

Ranges are disjoint **by construction**: never reuse a `(key, counter)`
range across paths or runs, and never let a path's counter increments cross
into the next path's range. Validate and record in the PR: per-stream
uniformity (KS test over ≥10⁴ streams/values with stated acceptance
p-value), cross-stream correlation ≈ 0, no duplicate sequences, and
bit-reproducibility of each path's sequence independent of
dispatch/workgroup partitioning.

## Profiling evidence required

Time only after explicit completion (fence wait + readback) or with GPU
timestamp queries converted by the device's timestamp period — timing an
async submit measures enqueue, not execution. State sync points, whether
init/allocation are inside the reported ops/sec, warmup/repetitions, AC vs
battery, device/driver/backend, and a **same-machine CPU-only baseline**
with identical inputs and precision. Report separately: CPU prep, GPU init,
allocation, H→D and D→H transfer, kernel time, sync, total wall time —
overlapping phases are not summed as if sequential. Headline numbers are
completed operations/simulations/steps per second, never submitted counts.
