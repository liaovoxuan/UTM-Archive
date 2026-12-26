# 当前目录验收与来源

更新于 2026-12-26。

- Linux 的 QEMU 后端按架构合并为 **ARM64、x86_64 两个通用模板**，另提供一个 ARM64 Apple .utm 完整配置。Ubuntu、Debian、Fedora、Kali、openSUSE、Alpine 等使用支持 UEFI / VirtIO 的对应架构介质；发行版名称仍可搜索。不以“通用”冒充每个发行版都已实测。
- 当前目录 **50 项、49 个下载**，Sierra 一项暂停。
- 已验证共 **12 项**：System 7.1、Linux Apple（Linux 2 参照）、Puma、OS X 10.8、Windows XP 32 位与 Windows NT 4.0 保留用户可用确认；六项按用户授权对齐本机可用实例并逐字段对照，包括 Windows 3.11 / 98 i386、Windows 10 x86_64、Windows 11 ARM64 图形加速、Linux 通用 ARM64（覆盖本机 Debian）、Mac OS 9.2.2。**配置对照不冒充本轮安装器重测，不继承到其他架构、后端或未测试发行版。** 详见 [MacD 对照记录](macd-comparison.html)。
- Linux 原 18 个发行版/变体 recipe 移至 `archive/linux-v1/`，不再挤占目录。原 17 个可下载 ZIP 保留兼容旧链接，仍参与校验；暂停的 Arch ARM 不发布。旧版本初次报告保存在 [AUDIT-initial.md](../archive/AUDIT-initial.md)。
- [上传入口](../submit.html) 使用 GitHub Issue Forms 的必填 ZIP 上传字段；投稿默认 `submission` / `needs-validation`，由维护者查看与验证。**没有从公开投稿自动发布正式下载的流程**。规则与操作见 [REVIEW.md](REVIEW.md)。

## 内容要求和检查

普通下载提供配置、说明、图标与新建全零 QCOW2 安装目标盘；10.8 另带经单独审计的 EFI 引导组件及上游随附变量模板，Apple 创建包不带磁盘。绝不带安装镜像或已安装系统盘。投稿更严格：不要附带任何虚拟磁盘，维护者会重新创建空盘。

`build_catalog.py` 和 `verify_catalog.py` 对正式包检查 plist、文件引用、逐文件清单、ZIP CRC、SHA-256、客户机区段全零、QCOW2 结构和身份唯一性。旧下载同样验证。投稿可先通过 `review_submission.py` 检查，它只读取 ZIP/plist 数据，不执行、不导入、不自动发布；内容检查不等于安装器验证。

## WorkBuddy 输入核验

输入实际为 33 个包（17 Windows、16 Linux）；原文件未改。23 个 QCOW2 的所有客户机区段确认为零；10 个 raw 的已分配区段全部读取并检查全零。raw 的 map 显示 data=true 不表示含已有系统。

13 个配置引用不存在的 OVMF.bin，已移除并改用 UTM 自带自动 UEFI。两个 Windows ARM Apple 后端配置使用 None 引导器，发布修订为 QEMU/HVF。Linux 最终按两种架构统一硬件，原始修订记录仍可复查。

逐包源哈希、空盘检查方法与初次修订见 [workbuddy-audit.json](workbuddy-audit.json)。

## 来源与许可

网页与新配置 MIT；经典 PPC Mac 的参数、图标来自 [adespoton/utmconfigs](https://github.com/adespoton/utmconfigs)，保留逐包 Unlicense。没有直接分发其 System 7.1 安装盘、m68k ROM、未完成内容审核的其他 Intel Mac EFI 磁盘。完整外部来源调查及官方依据见初次报告。

官方投稿能力依据：[Issue Forms 语法](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms)、[upload 字段](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-githubs-form-schema)、[附件限制](https://docs.github.com/en/get-started/writing-on-github/working-with-advanced-formatting/attaching-files)。

## 复现

```sh
python3 scripts/build_catalog.py
python3 scripts/verify_catalog.py
python3 scripts/test_review_submission.py
```

构建依赖 Python 3、qemu-img 与 macOS plutil；正常重建不依赖 WorkBuddy 原目录。`import_sources.py` 是初次导入工具，不用于日常重建；重新导入前需保留去重与用户验证状态。


## Apple 虚拟化创建预设（2026-12-05 补充）

新增 macOS 12 Monterey+ 与 Linux ARM64 Apple Virtualization 创建包。目录现有 40 项、39 个下载；其中两个为本机创建预设，既不包含磁盘，也不包含安装镜像或平台身份。普通 .utm 包仍提供新建空白 QCOW2 目标盘。

硬件预设只读参考 MacD 的 macOS / Kali Apple 实例。脚本使用 UTM 的 AppleScript 创建接口返回新实例，只对这个实例应用硬件预设；UUID、MAC、驱动器身份、macOS 平台模型和机器标识、辅助存储、Linux EFI 变量及 raw 空盘均由 UTM 在接收者本机创建。不会查找、克隆或修改用户已有实例。

脚本需 Apple Silicon、macOS 13+、位于 /Applications/UTM.app 且支持相应创建命令的 UTM；不支持该接口时可按 README 使用新建向导。macOS 使用用户自行选择且通过兼容性检查的 IPSW；Linux 使用用户自行选择的 ARM64 UEFI ISO。脚本不会启动虚拟机或安装系统。

已核对预设字段、编译 AppleScript、用隔离配置测试硬件应用时保留新实例身份，并核验两个 ZIP 的逐文件摘要与严格文件清单。创建流程与安装器未完整运行，两个新项保持待验证；已验证数量仍为 7。详见 [Apple 预设对照 JSON](apple-presets.json)。

官方依据：[UTM 脚本示例](https://docs.getutm.app/scripting/cheat-sheet/)、[macOS 客户机](https://docs.getutm.app/guest-support/macos/)、[Apple 后端启动设置](https://docs.getutm.app/settings-apple/boot/)。


## OS X 10.8 Mountain Lion（2026-12-05）

按用户确认新增原始 10.8 x86_64 配置，标记“可用（用户确认）”；本轮未重新启动安装器。采用未改名的上游原始包，保留 Penryn、4 核、2048 MiB、Q35 与原 UEFI / OpenCore 引导路径，不使用后来改名为 Sierra 的实验副本。

原安装目标盘已有非零文件系统数据，不复制；构建时重新生成全零的 64 GiB QCOW2。EFI 引导卷只保留 EFI/ 下 14 个非隐藏引导文件，逐个确认内容哈希与来源相同；删除 186 个旧日志、索引及隐藏元数据文件，清空目录空闲区和释放的簇。EFI 卷不是安装镜像或已安装系统盘。OVMF 与随附 EFI 变量模板哈希均与原始上游 ZIP 一致，没有复制个人实例的 NVRAM。各组件来源与条款分别注明，不将第三方固件或驱动一概标为 Unlicense。

见 [逐文件引导审计](mountain-lion-audit.json)。该次更新后目录为 41 项、40 个下载、8 项已验证；后续验证记录见下文。

## Windows XP 32 位（2026-12-06）

用户明确确认 `windows-xp-i386` 配置包验证通过，按安装器启动与操控标准标记已验证。该次更新后共 9 项已验证。XP x86_64 仅保留使用 32 位安装介质可启动的记录，64 位安装介质仍未验证。此次只更新验证记录和下载包说明，配置、目标空盘及其他文件内容不变。

## Windows NT 4.0（2026-12-06）

用户确认 `windows-nt4-i386` 安装程序正常加载，且安装后鼠标可用，按用户要求标记可用，当前共 10 项已验证。此次实测以 DOS 加载光驱驱动和 MSCDEX 后，从 NT 光盘运行 `I386\WINNT /B`；不具备光盘引导记录的 ISO 需要此前置准备，或改用兼容的 NT 安装启动软盘。光盘设备使用 CD/DVD (ISO) 映像、IDE，目标硬盘保持可写。

用户已确认安装程序加载与安装后鼠标可用；其他安装后功能尚未逐项验证。仅更新验证记录和包内说明，配置与全零目标盘字节未改变；DOS、光驱驱动、引导软盘和安装介质均未加入正式下载。

## 中英文安装注释（2026-12-06）

全部 57 个下载包已更新安装概览，包括 38 个普通配置、17 个保留旧链接的 Linux 配置和 2 个 Apple 创建包。普通与历史配置写入 UTM 的 Info/Information.Notes；Apple 预设在 UTM 新建实例后把对应流程写入新实例注释。安装器启动、磁盘初始化、软盘/多光盘更换、阶段性重启和最终弹出时机按系统区分；macOS IPSW 没有 ISO 弹出步骤，10.8 保留独立 EFI 引导盘，NT/2000/XP 保留光盘直到图形安装完成。

配置源共 58 份（含暂停的 Arch ARM 历史源），另有暂停下载的 Sierra 安装概览，共 59 条中英文流程。硬件、磁盘内容、引导文件和身份字节/字段保持不变；此次没有重新启动安装器，没有变更 10 项已验证状态。逐包对照见 [安装注释验收](installation-notes-audit.json)，流程与官方/上游依据见 [安装流程索引](installation-guides.json)。


## System 7.1 至 Mac OS 8.1 补录（2026-12-26）

新增 9 个 m68k / Quadra 800 标准 .utm 配置；System 7.1 按用户确认保留“原配置可用”记录，其他 8 项标为待验证。仅复制原 CPU、显示、输入等硬件设置及上游许可证；没有复制源 ROM、安装 CD、安装硬盘、原系统目标盘或 PRAM。重新生成 1 GiB 全零 QCOW2 与 512 字节全零 PRAM，BIOS、SCSI 光驱及安装硬盘为留空的外部介质槽。需用户自行提供 ROM 和匹配的安装介质。

验证范围是 plist、官方外部驱动器表示、文件引用、许可证、全零存储、ZIP 校验与原配置字段对照。本轮未重跑安装器，也没有将用户对 System 7.1 的确认扩展到其他版本。见 [m68k 审计](m68k-audit.json)。上游本地副本中其他未处理的 Intel EFI 配置在 [覆盖清单](source-coverage.json) 明列，未混同为已发布或已验证。
