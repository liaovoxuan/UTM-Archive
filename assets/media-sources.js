// External installation-media landing pages. No image files or expiring direct links.
window.UTM_MEDIA_SOURCES={
  "updated": "2026-12-06",
  "scope": "Modern installation-media source pages only; no OS images are hosted or bundled.",
  "groups": [
    {
      "id": "windows",
      "title": "Windows 10 / 11",
      "titleEn": "Windows 10 / 11",
      "description": "按配置架构进入微软对应的 ISO 下载页面。",
      "descriptionEn": "Open Microsoft’s ISO page for your configuration’s architecture."
    },
    {
      "id": "apple",
      "title": "Apple · macOS",
      "titleEn": "Apple · macOS",
      "description": "Apple 虚拟化使用兼容 IPSW；其他 macOS 安装器从 Apple 官方说明获取。",
      "descriptionEn": "Apple Virtualization uses a compatible IPSW; other macOS installers are linked through Apple’s instructions."
    },
    {
      "id": "linux",
      "title": "Linux · 中科大镜像站",
      "titleEn": "Linux · USTC Mirrors",
      "description": "选择发行版和架构，再查找安装 ISO。镜像目录是否提供所需版本，以站点当前内容为准。",
      "descriptionEn": "Choose a distribution and architecture, then its installer ISO. Available versions depend on the mirror’s current contents."
    },
    {
      "id": "domestic",
      "title": "国产 Linux · 官方入口",
      "titleEn": "Chinese Linux distributions · Official portals",
      "description": "这些入口指向各系统官网。ARM64 专用硬件镜像不保证兼容 UTM 通用虚拟平台，请核对安装介质的硬件支持。",
      "descriptionEn": "These links go to each vendor or community. Hardware-specific ARM64 images may not support UTM’s generic virtual platform; check the media’s supported hardware."
    }
  ],
  "sources": [
    {
      "id": "windows10",
      "group": "windows",
      "title": "Windows 10 · x86 / x64",
      "titleEn": "Windows 10 · x86 / x64",
      "description": "在微软页面选择版本、语言及架构，获取 ISO 光盘映像；不使用本站生成的临时直链。",
      "descriptionEn": "Choose an edition, language and architecture on Microsoft’s ISO page. Download links are issued by Microsoft.",
      "href": "https://www.microsoft.com/zh-cn/software-download/windows10ISO",
      "hrefEn": "https://www.microsoft.com/en-us/software-download/windows10ISO",
      "architectures": [
        "i386",
        "x86_64"
      ],
      "provider": "微软",
      "providerEn": "Microsoft",
      "kind": "official"
    },
    {
      "id": "windows11-x64",
      "group": "windows",
      "title": "Windows 11 · x64",
      "titleEn": "Windows 11 · x64",
      "description": "进入微软的 x64 ISO 下载区，适用于 x86_64 配置；不要选择安装助手来代替虚拟机安装镜像。",
      "descriptionEn": "Use Microsoft’s x64 ISO section for an x86_64 configuration. The Installation Assistant is not VM installation media.",
      "href": "https://www.microsoft.com/zh-cn/software-download/windows11",
      "hrefEn": "https://www.microsoft.com/en-us/software-download/windows11",
      "architectures": [
        "x86_64"
      ],
      "provider": "微软",
      "providerEn": "Microsoft",
      "kind": "official"
    },
    {
      "id": "windows11-arm64",
      "group": "windows",
      "title": "Windows 11 · ARM64",
      "titleEn": "Windows 11 · ARM64",
      "description": "微软单独提供 ARM64 ISO 页面，适用于 Windows 11 ARM64 及图形加速模板。",
      "descriptionEn": "Microsoft’s dedicated ARM64 ISO page is the source for the Windows 11 ARM64 and experimental graphics presets.",
      "href": "https://www.microsoft.com/zh-cn/software-download/windows11arm64",
      "hrefEn": "https://www.microsoft.com/en-us/software-download/windows11arm64",
      "architectures": [
        "aarch64"
      ],
      "provider": "微软",
      "providerEn": "Microsoft",
      "kind": "official"
    },
    {
      "id": "apple-ipsw",
      "group": "apple",
      "title": "macOS IPSW · Apple 虚拟化",
      "titleEn": "macOS IPSW · Apple Virtualization",
      "description": "前往 ipsw.me 的 Mac 分类选择恢复镜像；下载指向 Apple 服务器，版本是否可用仍由 UTM 与宿主检查。",
      "descriptionEn": "Choose a Mac restore image on ipsw.me. Downloads point to Apple servers; UTM and the host still determine compatibility.",
      "href": "https://ipsw.me/product/Mac/",
      "hrefEn": "https://ipsw.me/product/Mac/",
      "architectures": [
        "aarch64"
      ],
      "provider": "IPSW Downloads",
      "providerEn": "IPSW Downloads",
      "kind": "index"
    },
    {
      "id": "apple-installers",
      "group": "apple",
      "title": "其他 macOS 安装器",
      "titleEn": "Other macOS installers",
      "description": "通过 Apple 官方说明进入对应版本的 App Store 或网页下载。DMG / PKG / 安装器 App 通常还需准备成适用的启动介质。",
      "descriptionEn": "Use Apple’s instructions to reach the relevant App Store or browser download. A DMG, PKG or installer app usually still needs preparation as suitable boot media.",
      "href": "https://support.apple.com/zh-cn/102662",
      "hrefEn": "https://support.apple.com/en-us/102662",
      "architectures": [
        "x86_64"
      ],
      "provider": "Apple 支持",
      "providerEn": "Apple Support",
      "kind": "official"
    },
    {
      "id": "ustc",
      "group": "linux",
      "title": "选择 Linux 发行版",
      "titleEn": "Choose a Linux distribution",
      "description": "中科大镜像站总入口。选择安装镜像目录，并核对架构、ISO 类型及上游校验值；软件包仓库不能直接用来启动安装。",
      "descriptionEn": "USTC’s main mirror index. Choose installation images and verify architecture, ISO type and upstream checksums; a package repository is not boot media.",
      "href": "https://mirrors.ustc.edu.cn/",
      "hrefEn": "https://mirrors.ustc.edu.cn/",
      "architectures": [
        "x86_64",
        "aarch64"
      ],
      "provider": "中国科学技术大学",
      "providerEn": "University of Science and Technology of China",
      "kind": "mirror"
    },
    {
      "id": "ubuntu-x64",
      "group": "linux",
      "title": "Ubuntu · x86_64",
      "titleEn": "Ubuntu · x86_64",
      "description": "进入 ubuntu-releases，选择仍受支持的版本与 amd64 安装 ISO。",
      "descriptionEn": "Browse ubuntu-releases for a supported release and an amd64 installer ISO.",
      "href": "https://mirrors.ustc.edu.cn/ubuntu-releases/",
      "hrefEn": "https://mirrors.ustc.edu.cn/ubuntu-releases/",
      "architectures": [
        "x86_64"
      ],
      "provider": "中科大镜像站",
      "providerEn": "USTC Mirrors",
      "kind": "mirror"
    },
    {
      "id": "ubuntu-arm64",
      "group": "linux",
      "title": "Ubuntu · ARM64",
      "titleEn": "Ubuntu · ARM64",
      "description": "进入 ubuntu-cdimage，按发行版目录寻找 ARM64 / aarch64 安装 ISO；注意区分通用安装盘和开发板镜像。",
      "descriptionEn": "Browse ubuntu-cdimage for ARM64/aarch64 installer ISOs. Distinguish generic installation media from board-specific images.",
      "href": "https://mirrors.ustc.edu.cn/ubuntu-cdimage/",
      "hrefEn": "https://mirrors.ustc.edu.cn/ubuntu-cdimage/",
      "architectures": [
        "aarch64"
      ],
      "provider": "中科大镜像站",
      "providerEn": "USTC Mirrors",
      "kind": "mirror"
    },
    {
      "id": "debian",
      "group": "linux",
      "title": "Debian",
      "titleEn": "Debian",
      "description": "进入 debian-cd，按 amd64 / arm64 选择 netinst 或 DVD ISO；网络安装盘需要可用网络。",
      "descriptionEn": "Browse debian-cd, choose amd64/arm64, then a netinst or DVD ISO. Netinst requires networking for additional packages.",
      "href": "https://mirrors.ustc.edu.cn/debian-cd/",
      "hrefEn": "https://mirrors.ustc.edu.cn/debian-cd/",
      "architectures": [
        "x86_64",
        "aarch64"
      ],
      "provider": "中科大镜像站",
      "providerEn": "USTC Mirrors",
      "kind": "mirror"
    },
    {
      "id": "fedora",
      "group": "linux",
      "title": "Fedora",
      "titleEn": "Fedora",
      "description": "进入 releases，按版本、Workstation / Server 和 x86_64 / aarch64 查找 ISO 目录。",
      "descriptionEn": "Open releases and select a release, Workstation/Server and x86_64/aarch64 to find installer ISOs.",
      "href": "https://mirrors.ustc.edu.cn/fedora/",
      "hrefEn": "https://mirrors.ustc.edu.cn/fedora/",
      "architectures": [
        "x86_64",
        "aarch64"
      ],
      "provider": "中科大镜像站",
      "providerEn": "USTC Mirrors",
      "kind": "mirror"
    },
    {
      "id": "alpine",
      "group": "linux",
      "title": "Alpine Linux",
      "titleEn": "Alpine Linux",
      "description": "选择稳定版本，再进入 releases 与对应架构目录；选择适合虚拟机的安装 ISO。",
      "descriptionEn": "Choose a stable release, open its releases and architecture directory, and select a VM-appropriate installer ISO.",
      "href": "https://mirrors.ustc.edu.cn/alpine/",
      "hrefEn": "https://mirrors.ustc.edu.cn/alpine/",
      "architectures": [
        "x86_64",
        "aarch64"
      ],
      "provider": "中科大镜像站",
      "providerEn": "USTC Mirrors",
      "kind": "mirror"
    },
    {
      "id": "arch",
      "group": "linux",
      "title": "Arch Linux · x86_64",
      "titleEn": "Arch Linux · x86_64",
      "description": "进入 ISO 目录获取 x86_64 安装盘。此入口不提供可直接替代它的通用 Arch Linux ARM 安装 ISO。",
      "descriptionEn": "Get x86_64 installation media from the ISO directory. This is not a generic Arch Linux ARM installer source.",
      "href": "https://mirrors.ustc.edu.cn/archlinux/iso/",
      "hrefEn": "https://mirrors.ustc.edu.cn/archlinux/iso/",
      "architectures": [
        "x86_64"
      ],
      "provider": "中科大镜像站",
      "providerEn": "USTC Mirrors",
      "kind": "mirror"
    },
    {
      "id": "opensuse",
      "group": "linux",
      "title": "openSUSE",
      "titleEn": "openSUSE",
      "description": "按发行版进入 distribution 或 tumbleweed，再选择对应架构的安装 ISO；不要混用软件源目录。",
      "descriptionEn": "Choose distribution or tumbleweed, then installer ISOs for the correct architecture, rather than a package repository directory.",
      "href": "https://mirrors.ustc.edu.cn/opensuse/",
      "hrefEn": "https://mirrors.ustc.edu.cn/opensuse/",
      "architectures": [
        "x86_64",
        "aarch64"
      ],
      "provider": "中科大镜像站",
      "providerEn": "USTC Mirrors",
      "kind": "mirror"
    },
    {
      "id": "kali",
      "group": "linux",
      "title": "Kali Linux",
      "titleEn": "Kali Linux",
      "description": "进入 kali-images，选择适用于虚拟平台和架构的 Installer ISO；ARM 设备专用镜像不等同于通用 UEFI 安装盘。",
      "descriptionEn": "Browse kali-images for an Installer ISO supporting your architecture and virtual platform. An ARM device image is not a generic UEFI installer.",
      "href": "https://mirrors.ustc.edu.cn/kali-images/",
      "hrefEn": "https://mirrors.ustc.edu.cn/kali-images/",
      "architectures": [
        "x86_64",
        "aarch64"
      ],
      "provider": "中科大镜像站",
      "providerEn": "USTC Mirrors",
      "kind": "mirror"
    },
    {
      "id": "uos",
      "group": "domestic",
      "title": "统信 UOS",
      "titleEn": "UnionTech UOS",
      "description": "统信官方专业版下载入口，按页面选择产品、版本和架构；登录、试用及授权要求以官网为准。",
      "descriptionEn": "UnionTech’s professional-edition download portal. Select the product, version and architecture; follow the vendor’s login, trial and licensing requirements.",
      "href": "https://www.chinauos.com/resource/download-professional",
      "hrefEn": "https://www.chinauos.com/resource/download-professional",
      "architectures": [
        "x86_64",
        "aarch64"
      ],
      "provider": "统信软件",
      "providerEn": "UnionTech",
      "kind": "official"
    },
    {
      "id": "kylin",
      "group": "domestic",
      "title": "银河麒麟",
      "titleEn": "Kylin OS",
      "description": "麒麟软件官方试用申请与下载页面。按 Intel / AMD 或对应 ARM 平台选择，勿把龙芯等其他架构镜像用于本目录的 x86 / ARM 模板。",
      "descriptionEn": "Kylin’s official trial and download portal. Choose Intel/AMD or the matching ARM platform; LoongArch and other architectures are not interchangeable with these x86/ARM presets.",
      "href": "https://www.kylinos.cn/support/trial/",
      "hrefEn": "https://www.kylinos.cn/support/trial/",
      "architectures": [
        "x86_64",
        "aarch64"
      ],
      "provider": "麒麟软件",
      "providerEn": "KylinSoft",
      "kind": "official"
    },
    {
      "id": "deepin",
      "group": "domestic",
      "title": "deepin 深度操作系统",
      "titleEn": "deepin",
      "description": "深度社区官方系统下载页。ARM64 镜像可能限定处理器平台，下载前核对支持清单。",
      "descriptionEn": "deepin’s official download page. ARM64 images may target specific processors; check the supported-hardware list first.",
      "href": "https://www.deepin.org/zh/download/",
      "hrefEn": "https://www.deepin.org/en/download/",
      "architectures": [
        "x86_64",
        "aarch64"
      ],
      "provider": "深度科技社区",
      "providerEn": "deepin Community",
      "kind": "official"
    },
    {
      "id": "openkylin",
      "group": "domestic",
      "title": "openKylin 开放麒麟",
      "titleEn": "openKylin",
      "description": "开放麒麟社区官方下载页，区分桌面、服务器、开发板和 WSL；虚拟机应选择匹配架构的安装介质。",
      "descriptionEn": "openKylin’s official download page distinguishes desktop, server, board and WSL images. Choose installation media matching the VM architecture.",
      "href": "https://www.openkylin.top/downloads/",
      "hrefEn": "https://www.openkylin.top/downloads/",
      "architectures": [
        "x86_64",
        "aarch64"
      ],
      "provider": "openKylin 社区",
      "providerEn": "openKylin Community",
      "kind": "official"
    },
    {
      "id": "openeuler",
      "group": "domestic",
      "title": "openEuler 开源欧拉",
      "titleEn": "openEuler",
      "description": "openEuler 社区官方下载中心，按版本与 x86_64 / aarch64 选择安装 ISO，区分容器与云镜像。",
      "descriptionEn": "openEuler’s official download center. Select the release and x86_64/aarch64 installer ISO rather than a container or cloud image.",
      "href": "https://www.openeuler.org/zh/download/",
      "hrefEn": "https://www.openeuler.org/en/download/",
      "architectures": [
        "x86_64",
        "aarch64"
      ],
      "provider": "openEuler 社区",
      "providerEn": "openEuler Community",
      "kind": "official"
    },
    {
      "id": "anolis",
      "group": "domestic",
      "title": "Anolis OS 龙蜥",
      "titleEn": "Anolis OS",
      "description": "龙蜥社区官方下载中心，选择匹配架构的 ISO；Docker 和云镜像不作为本目录的光盘安装介质。",
      "descriptionEn": "OpenAnolis’s official download center. Choose an ISO for the correct architecture; Docker and cloud images are not CD installation media for these presets.",
      "href": "https://openanolis.cn/download/",
      "hrefEn": "https://openanolis.cn/download/",
      "architectures": [
        "x86_64",
        "aarch64"
      ],
      "provider": "龙蜥社区",
      "providerEn": "OpenAnolis Community",
      "kind": "official"
    }
  ]
};
