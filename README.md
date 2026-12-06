# UTM Archive

不含安装镜像与预装系统的 UTM 配置档案馆。

网站：https://liaovoxuan.github.io/UTM-Archive/

- 41 个目录项，40 个下载；Sierra 暂停下载。Linux 提供 ARM64 / x86_64 QEMU 模板和 ARM64 Apple 虚拟化创建预设，旧发行版下载保留兼容链接。
- Windows、Linux、经典 PowerPC 与 Intel Mac、BSD，支持系统分类、搜索、架构、后端和验证状态筛选。
- 页顶支持中文 / English 切换，记住访客选择；目录、详情、使用说明、投稿及公开验收页均提供英文。可用 `?lang=en` 或 `?lang=zh` 分享指定语言；两种语言的投稿入口分别打开对应的 GitHub 表单。
- 普通包包含配置、说明、可选图标与新建空白 QCOW2 安装目标盘，提供 SHA-256。OS X 10.8 另含经逐文件审计、清除旧日志与元数据的 EFI 引导组件，保留原引导文件内容和上游随附变量模板；不含安装镜像或已安装系统盘。
- 新增 macOS 12 Monterey+ 和 Linux ARM64 Apple 虚拟化创建包：只含硬件预设、说明与脚本，由使用者本机的 UTM 生成新实例、raw 空盘与平台标识，不分发磁盘或安装镜像。需 Apple Silicon、macOS 13+ 和支持相应 AppleScript 创建命令的 UTM；创建流程及安装器待实测。
- 已验证 8 项：Puma 和 OS X 10.8 为用户可用确认；Windows 3.11 / 98、Windows 10 x86_64、Windows 11 ARM64 图形加速、Linux ARM64（Debian 参照）、Mac OS 9.2.2 为按用户授权对齐本机可用配置并核验一致。详情注明验证方式，参见 [MacD 对照记录](docs/macd-comparison.html)。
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

网站无需 npm、CDN 或 GitHub API；相对链接兼容 GitHub Pages 项目路径。`.nojekyll` 让静态文件直接发布。仓库现有 Pages 源为 main 分支根目录。

## 许可

网页及新配置 MIT；adespoton/utmconfigs 的派生内容保留逐包 Unlicense。安装镜像与已安装磁盘均不在分发范围内。

- [配置内中英文安装流程](docs/installation-guides.json)：按操作系统说明安装、换盘、重启与弹出介质；同步普通及历史 .utm 注释、Apple 创建预设和包内 README。
