# UTM Archive

不含安装镜像与预装系统的 UTM 配置档案馆。

网站：https://liaovoxuan.github.io/UTM-Archive/

- 54 个目录项，52 个可下载配置；Sierra 与 Arch Linux ARM 暂停下载。
- Windows、Linux、经典 PowerPC Mac、BSD，支持系统分类、搜索、架构和验证状态筛选。
- 每个包包含配置、说明、可选图标与新建空白 QCOW2 目标盘，提供 SHA-256。
- Puma 的安装器操控由用户确认；其他包**安装器待实测**，不把内容检查当作启动成功。
- 公众号：**UTM老玩家**。

## 内容

`templates/` 保存构建配置与 recipe；`downloads/` 提供实际 ZIP 与校验值；`catalog.json` 是公开索引；`docs/AUDIT.md` 记录来源、发现的问题、修订与验证限制。

## 开发与验证

```sh
python3 scripts/build_catalog.py
python3 scripts/verify_catalog.py
python3 -m http.server 8768 --bind 127.0.0.1
```

构建需 Python 3、qemu-img 和 macOS plutil。浏览 `http://127.0.0.1:8768/`。

网站无需 npm、CDN 或 GitHub API；相对链接兼容 GitHub Pages 项目路径。`.nojekyll` 让静态文件直接发布。仓库现有 Pages 源为 main 分支根目录。

## 许可

网页及新配置 MIT；adespoton/utmconfigs 的派生内容保留逐包 Unlicense。安装镜像与已安装磁盘均不在分发范围内。
