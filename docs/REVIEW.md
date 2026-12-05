# 查看与验证配置投稿

公开入口：https://liaovoxuan.github.io/UTM-Archive/submit.html

[待验证队列](https://github.com/liaovoxuan/UTM-Archive/issues?q=is%3Aissue%20is%3Aopen%20label%3Asubmission%20label%3Aneeds-validation) · [所有投稿](https://github.com/liaovoxuan/UTM-Archive/issues?q=is%3Aissue%20label%3Asubmission)

投稿者使用 GitHub 账号，通过表单上传纯配置 ZIP（GitHub 的 ZIP 附件限制为 25 MB）。附件、来源说明、测试环境与后续讨论公开。投稿自动标记 `submission` 与 `needs-validation`，分配给维护者 liaovoxuan。**没有自动发布投稿附件的流程。**

## 投稿包约定

投稿只接收 config.plist、README、许可证与可选 PNG/ICNS 图标。不接收任何虚拟磁盘，即使空盘也应删去；也不接收安装镜像、ROM、内核、根文件系统、授权书签与个人数据。目标盘文件名、容量、接口填在投稿表单里，正式包中的空白盘由维护者生成。

## 维护者处理步骤

1. 打开待验证投稿，先读来源、许可、硬件参数与已知问题。下载 ZIP 后运行：

   ```sh
   python3 scripts/review_submission.py /path/to/submission.zip --report /tmp/submission-review.json
   ```

   检查器仅把 ZIP 与 plist 当数据读取，不解压到宿主、不运行其中内容、不导入 UTM。它拒绝磁盘/安装镜像、额外可执行文件、越界路径、重复文件、符号链接、宿主路径与授权书签。它检查的是内容与结构，**不能据此断言配置启动成功或完全安全**。

2. 检查 QEMU 额外参数、共享目录/设备、CPU/显示/输入与固件引用。需要补充资料时移除 `needs-validation`、添加 `needs-changes`，在投稿中说明需要补充的内容；收到更新后再改回待验证。
3. 在独立副本里新建空白目标盘，用自己的安装介质测试。验收范围为：能进入安装器，键盘输入、鼠标移动和点击正常；不要求完整安装。记录主机芯片、UTM 版本、镜像版本与实际测试的架构/显示方案。
4. 通过后添加 `validated`、移除 `needs-validation`。未采纳时添加 `rejected`，写明原因后关闭投稿。`validated` 只表示审核结果；它不会自动把附件加入目录。
5. 上架时手动建立 `templates/<id>.utm/config.plist` 和 `recipe.json`，复制必要说明与许可，填写验证证据。磁盘由构建器重新生成，不从投稿中复制。运行：

   ```sh
   python3 scripts/build_catalog.py
   python3 scripts/verify_catalog.py
   ```

   确认正式包没有安装镜像或已安装磁盘后提交发布，并在投稿里附上最终配置链接和验证记录。

## 标签

| 标签 | 含义 |
|---|---|
| submission | 配置投稿 |
| needs-validation | 等待检查与实测 |
| needs-changes | 等待投稿者补充或修订 |
| validated | 维护者已验证；是否已上架以最终下载链接为准 |
| rejected | 未采纳 |

投稿采用 GitHub 官方 Issue Forms 上传字段；扩展名限制只限制 ZIP，不替代内容审核。用户不能通过投稿直接改写网站目录或正式下载。

## 已知可用实例的配置对照

维护者明确确认某个本机实例可用并授权以配置一致作为验证标准时，可使用 `compare_macd.py`。该脚本默认只读比较；`--align` 只修改 Archive 模板，读取原盘容量但不复制或挂载系统盘。比较包括全部硬件、启动设备顺序与容量，忽略身份、媒体内容与运行状态。记录 `working-local-config-match`、来源哈希与覆盖范围，并注明 `guest_boot_retested=false`。不可将社区投稿者未经验证的自报可用自动视为已知参照。
