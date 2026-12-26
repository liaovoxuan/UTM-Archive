# UTM Archive

不含安装镜像与预装系统的 UTM 配置档案馆。

网站：https://liaovoxuan.github.io/UTM-Archive/

- 50 个目录项，49 个下载；Sierra 暂停下载。Linux 提供 ARM64 / x86_64 QEMU 模板和 ARM64 Apple 虚拟化 .utm 配置，旧发行版下载保留兼容链接。
- Windows、Linux、经典 PowerPC 与 Intel Mac、BSD，支持系统分类、搜索、架构、后端和验证状态筛选。
- 页顶支持中文 / English 切换，记住访客选择；目录、详情、使用说明、投稿及公开验收页均提供英文。可用 `?lang=en` 或 `?lang=zh` 分享指定语言；两种语言的投稿入口分别打开对应的 GitHub 表单。
- 普通包包含配置、说明、可选图标与新建空白 QCOW2 安装目标盘，提供 SHA-256。OS X 10.8 另含经逐文件审计、清除旧日志与元数据的 EFI 引导组件，保留原引导文件内容和上游随附变量模板；不含安装镜像或已安装系统盘。
- macOS 12 Monterey+ 提供本机创建包：只含硬件预设、说明与脚本，由使用者本机的 UTM 生成新实例、raw 空盘与平台标识，不分发磁盘或安装镜像。需 Apple Silicon、macOS 13+ 和支持相应 AppleScript 创建命令的 UTM；创建流程及安装器待实测。
- 已验证 12 项：System 7.1、Puma、OS X 10.8、NT 4.0、XP 32 位和 Linux Apple（Linux 2 参照）为用户可用确认；Windows 3.11 / 98、Windows 10 x86_64、Windows 11 ARM64 图形加速、Linux ARM64（Debian 参照）、Mac OS 9.2.2 为按用户授权对齐本机可用配置并核验一致。详情注明验证方式，参见 [MacD 对照记录](docs/macd-comparison.html)。
- [公开上传配置](https://liaovoxuan.github.io/UTM-Archive/submit.html)：GitHub 表单接收纯配置 ZIP，由维护者验证后手动上架。
- [查看与验证投稿](docs/REVIEW.md)。
- 公众号：**UTM老玩家**。

- [文档中心](https://liaovoxuan.github.io/UTM-Archive/docs/)：11 篇中英文配置教程，支持搜索、后端筛选及章节直达；按 UTM 官方应用入口操作，注明版本要求和来源。

## 内容

`templates/` 保存普通模板与 recipe；`presets/apple/` 保存 Apple 硬件预设，`scripts/apple-kit/` 是本机创建脚本；`downloads/` 提供实际 ZIP 与校验值；`catalog.json` 是公开索引；`docs/AUDIT.md` 记录来源、修订与验证限制。

## 开发与验证

```sh
python3 scripts/build_catalog.py
python3 scripts/verify_catalog.py
python3 scripts/test_i18n.py
python3 scripts/test_docs.py
python3 scripts/test_apple_presets.py
python3 scripts/test_mountain_lion.py
python3 -m http.server 8768 --bind 127.0.0.1
```

构建需 Python 3、qemu-img 和 macOS plutil。浏览 `http://127.0.0.1:8768/`。

网站无需 npm 或 CDN；IP 地区识别使用 Country.is，IPQuery 备用。相对链接兼容 GitHub Pages 项目路径。`.nojekyll` 让静态文件直接发布。仓库现有 Pages 源为 main 分支根目录。

## 许可

网页及新配置采用 [MIT 英文原文](LICENSE)，另提供 [简体中文参考译文](LICENSE.zh-CN.md)。中文译文仅供理解，如有歧义或不一致，以英文原文为准。adespoton/utmconfigs 的派生内容保留逐包 Unlicense；第三方固件等组件仍按各自原许可证分发。安装镜像与已安装磁盘均不在分发范围内。

The Chinese translation is provided for reference. The English MIT license remains authoritative; separately licensed third-party components retain their original terms.

- [配置内中英文安装流程](docs/installation-guides.json)：按操作系统说明安装、换盘、重启与弹出介质；同步普通及历史 .utm 注释、Apple 创建预设和包内 README。


## 下载源与中国大陆访问

Gitee 镜像：https://gitee.com/liao-boxuan/UTM-Archive 。仅同步本仓库的配置与空白安装目标盘，不加入任何操作系统镜像或预装系统盘。

页面每次加载先识别当前公网 IP 的国家/地区代码。`CN` 自动锁定 Gitee；`HK`、`MO`、`TW` 和其他明确识别的地区默认使用 GitHub，并可切换 Gitee。识别超时、响应无效或两个服务均不可用时，固定使用 Gitee，不自动回退 GitHub。识别完成前不生成 ZIP 下载链接，避免点击时抢先走原站。代理或 VPN 出口会影响识别。

识别请求使用 `https://api.country.is/`，备用 `https://api.ipquery.io/?format=json`，不发送登录凭据或页面 Referer。本网站仅使用地区代码，不存储 IP、精确位置或跨访问的地区缓存；服务提供方仍会收到连接所需的公网 IP。

Gitee 下载链接固定到已核验提交，卡片、详情和 SHA-256 文件共用同一下载源。`docs/download-mirror-audit.json` 记录全部 57 个 ZIP 的匿名下载核验；`assets/download-mirror.js` 仅放行哈希匹配的包。新增或变更配置包若尚未核验 Gitee，暂停对应镜像下载。

更新镜像：先从 Gitee 仓库首页同步 GitHub；将 `scripts/verify_gitee_mirror.py` 的 `REVISION` 更新为镜像已包含的提交，再执行该脚本逐包校验。审阅生成的核验记录与下载清单，并按已批准的识别服务配置设置 `geolocationEnabled` 后发布。不要只改链接而跳过镜像内容校验。

下载源回归测试：`node --test scripts/test_downloads.cjs`。


## Linux Apple 虚拟化导入修复（2026-12-26）

Linux Apple 包已改为本机已验证的 Linux 2 完整 `.utm`：ARM64、4 核、8 GiB、UEFI、动态分辨率与共享网络。原配置仅增加中英文安装注释，原 ASIF 空盘和 EFI 文件完整保留。ASIF 与 Apple DiskImageKit 新建的同容量空盘对照，除磁盘 UUID 外逐字节一致，没有安装镜像或预装系统。需 Apple Silicon 与 macOS 26+；空盘虚拟容量 128 GiB，当前容器仅 4 MiB，随写入增长。解压 `linux-generic-apple-aarch64.utm.zip` 后双击其中的 `.utm` 导入，挂载自备 ARM64 UEFI Linux ISO 安装；安装完成并关机后清除 ISO，保留系统盘与 EFI。

验证依据为用户确认的 Linux 2 实例及对应硬件对照，不代表所有发行版的完整安装过程都已重测。详细记录：`docs/linux-apple-validation.json`。macOS Apple 创建包保持原有流程。


## m68k 配置补录（2026-12-26）

新增 9 项：System 7.1、7.1.1、7.1.2、7.5.3，以及 Mac OS 7.5.5、7.6.0、7.6.1、8.0、8.1。来源为本机保存的 adespoton/utmconfigs 配置，保留逐包 Unlicense。System 7.1 记录用户对本机原配置的实测确认；清理后的分发包未重新运行安装器，其余 8 项保持待验证。

使用 UTM 4.6.3+；m68k / Quadra 800、64 MiB 内存、1 GiB 全零空盘。需自行提供 Quadra 800 ROM 和匹配版本的安装介质，在 UTM 中挂载到预留 BIOS、SCSI CD 或安装硬盘槽。发布包不包含原 ROM、安装盘、预格式化目标盘或现有 PRAM；PRAM 重新生成 512 字节全零文件。包内中英文注释说明 HFS 初始化、安装及清除安装介质时机。原虚拟机与原安装镜像未修改。

参见 [m68k 逐包核验](docs/m68k-audit.json) 和 [来源覆盖与待处理项](docs/source-coverage.json)。Gitee 由维护者手动同步；尚未校验的新包在镜像下载入口显示待同步，不会自动改用 GitHub。
