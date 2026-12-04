# 配置包验收与来源

核验日期：2026-12-05。UTM 基准为本机 5.0.9；macOS 27.3，Apple Silicon。

## 验收结论

WorkBuddy 输入目录实际有 **33 个配置：17 Windows、16 Linux**。原目录只读，未覆盖任何原文件或既有虚拟机。

- **33 个安装目标盘均不含客户机数据**：23 个 QCOW2 的全部客户机区段经 `qemu-img map` 确认为零；10 个 raw 稀疏盘以 `SEEK_DATA/SEEK_HOLE` 找出所有已分配区段，实际读取并检查全零。raw 的 map 显示 data=true 本身不能证明已有系统，不能据此误报。
- **13 个 QEMU 配置引用缺失的 OVMF.bin**。修订版移除自定义 BIOS 项，启用 UTM 自动 UEFI，使用 UTM 自带配套固件。没有将个人虚拟机的变量区或 TPM 数据复制进下载包。
- 两个 Windows ARM Apple 后端配置使用 `OperatingSystem=None`。UTM 5.0.9 的 `vzBootloader()` 对此返回 nil，不能按“结构正确即可启动”验收。修订版改为 QEMU/HVF；另保留独立的 Windows 11 图形加速实验设置，未声称 DX11 实测通过。
- 八个 Linux Apple 后端配置改为 QEMU/HVF 发布版本，使用新建 QCOW2 空盘，避免巨型 raw 文件的分发和解压占用。它们是明确说明过后端变更的修订模板，**并未宣称 Apple 后端不可运行 Linux**。
- 经典 Windows 显式选择年代相符 CPU 与 PS/2 输入；Windows 3.11 的可移动软驱类型由 CD 改为 Disk，安装前仍需自己的 DOS。
- Arch Linux ARM 需要手工部署根文件系统，不能把通用 ISO 挂载流程套用到它，暂停下载。
- 原 README 所谓“QEMU 全设备启动”使用了设备/机型替代且只有短时无头初始化。这不足以证明原包可完整导入、更不足以证明安装器键鼠正常。本网站不沿用其“通过”结论。

逐包源配置 SHA-256、磁盘检查方法、缺失文件与修订见 [workbuddy-audit.json](workbuddy-audit.json)。没有在公开记录中放入本机绝对路径、原虚拟机镜像或个人配置快照。

## 发布内容与状态

目录共 54 项，52 项可下载、2 项暂停：

| 分类 | 目录项 | 内容 |
|---|---:|---|
| Windows | 17 | WorkBuddy 模板修订，包括三个 ARM64 方案 |
| Linux | 18 | 原 16 项与新增 Debian 13 ARM64 / x86_64；Arch ARM 暂停 |
| 经典 Mac | 17 | 16 个 PowerPC 配置；Sierra 暂停 |
| BSD | 2 | 新编 FreeBSD 15.1、OpenBSD 8.0 amd64 配置 |

所有可下载包都由 `scripts/build_catalog.py` 使用版本控制内的配置和**现场新建的全零 QCOW2**构建。没有从现有虚拟机复制系统盘；不附带 ISO、DMG、IPSW、内核、根文件系统或安装软盘。每个包都验证 plist、引用文件、磁盘区段全零、QCOW2 结构、ZIP CRC；附逐文件清单和下载包 SHA-256。

Puma 延用用户已确认可以操作安装器的 CUDA 配置，目标盘仍为 **4 GiB**。其他配置只有结构/内容核验，**未完成安装器实测**。Sierra 虽复用参考 EFI/OC，原生测试仍未显示安装器，不提供已知异常包下载。

本轮不直接重分发 m68k ROM、System 7.1 安装盘、Intel Mac 的 EFI 磁盘或尚未完成内容审核的其他 Mac 包。未将旧的 37 包合集作为下载链接，以免混入安装盘。

## 找到的外部来源

| 来源 | 调查结论 |
|---|---|
| [adespoton/utmconfigs](https://github.com/adespoton/utmconfigs) | 配置为主，上游 Unlicense；注意 System 7.1 包实际有安装盘。本版仅取已修订的 PPC 参数和图标，目标盘重新创建。保留逐包上游许可。 |
| [utmapp/vm-downloads](https://github.com/utmapp/vm-downloads/releases) | XP/7 有历史模板，已在 WorkBuddy 资料中参考；完整系统镜像不纳入。 |
| [3DCoded/utm-templates](https://github.com/3DCoded/utm-templates) | README 明确为 preinstalled templates，不符合本项目条件，未下载其系统盘。 |
| [tikoci/mikropkl](https://github.com/tikoci/mikropkl) | 有开放许可的模板生成代码，但当前 RouterOS CHR 产物会带操作系统镜像；仅作调查记录，未作为本网站纯配置下载。 |
| [ChristopherA/utm-alpine-kit](https://github.com/ChristopherA/utm-alpine-kit) | 面向自动安装与克隆的环境生成工具，不将其生成的已安装盘当纯配置分发。 |

未找到适合直接原样纳入的额外 Windows/Linux 纯配置包，因此新增项目明确标为 **UTM Archive 编写**，不冒称第三方现成配置或已完成安装器验证。

## 官方依据

- [UTM 5.0.9 Apple Boot 配置源码](https://github.com/utmapp/UTM/blob/v5.0.9/Configuration/UTMAppleConfigurationBoot.swift)：None 引导器返回 nil。
- [UTM 5.0.9 QEMU 配置源码](https://github.com/utmapp/UTM/blob/v5.0.9/Configuration/UTMQemuConfigurationQEMU.swift)：自动 UEFI 工厂变量复制与 TPM 创建逻辑。
- [Windows 安装指南](https://docs.getutm.app/guides/windows/)与[客户机工具文档](https://docs.getutm.app/guest-support/windows/)。
- [Debian 13 ARM64 手册](https://www.debian.org/releases/trixie/arm64/index.en.html)、[amd64 手册](https://www.debian.org/releases/trixie/amd64/index.en.html)。
- [FreeBSD 15.1 官方发行说明](https://www.freebsd.org/releases/15.1R/announce/)、[OpenBSD 8.0 官方说明](https://www.openbsd.org/80.html)。

## 许可

网站与新编配置使用仓库 MIT 许可。来自 adespoton 的配置与图标保留 Unlicense，包内包含 LICENSE.upstream；MIT 不替代上游许可。下载包不附带第三方操作系统或安装介质。

## 复现

`python3 scripts/build_catalog.py` 生成下载与索引，需要 Python 3、qemu-img、macOS plutil。
`python3 scripts/verify_catalog.py` 复查下载、内容清单与所有目标盘。

外部输入只在 `import_sources.py` 中读取；日常重建下载不依赖原输入目录。安装器实测只能在实际挂载正确介质并验证键鼠后，单独更新对应 recipe 的状态。
