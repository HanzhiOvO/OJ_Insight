# OJ Insight 性能测试

基线为 67f37c7，优化分支为 195fd3f。计时完成后增加的榜单备用源和大文件超时调整不经过这些基准路径。环境为 Apple M1、macOS 15.8.3、Rust 1.97.1。所有输入由脚本构造。

## Rust

1. 在两个临时源码目录分别运行一次本目录的 `bench.py`，向 db 和 xcpc 的单元测试临时注入两项忽略测试。重复运行脚本会移除测试。
2. 在各自的项目目录执行 `cargo test --locked --manifest-path src-tauri/Cargo.toml --lib --release temporary_perf --no-run`。将输出中对应测试可执行文件分别复制为优化版目录上一级的 `before-bin` 和 `after-bin`。
3. 在优化版目录运行本目录的 `measure.py`。每个进程串行跑两项基准，各自循环 4 次，丢弃首次耗时。先后顺序每轮互换，重复 6 轮。macOS 的 `/usr/bin/time -l` 采集整个测试进程的 CPU 时间和峰值 RSS，包含预热。统计量不能外推到桌面空闲占用。

## 浏览器调度

两个目录分别用 `pnpm install --frozen-lockfile` 和 `pnpm build` 构建，基线目录位于优化版目录的 `../base`。将本目录的 `sync-benchmark.ts` 复制到优化版 `tests/layout/sync-benchmark.spec.ts`，用仓库的 Playwright 配置选择 Chromium 项目并指定本机 Chrome 通道。六个平台的模拟命令各等待 150 毫秒。从第一次 sync_platform 开始计时，到六个命令完成后的 get_snapshot 调用为止。交替先后顺序，共 11 轮，去掉首轮。该基准不发出真实网站请求。

[原始记录](results.csv) 按指标、单位、版本、轮次、样本序号、数值排列。用每组的中位数计算降幅。内存范围有重叠。
