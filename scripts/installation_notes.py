"""Bilingual, OS-specific installation notes for UTM bundles and Apple creation kits."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UTM_DRIVES = 'https://docs.getutm.app/settings-qemu/drive/drive/'
CLASSIC_WINDOWS = 'https://docs.getutm.app/guides/classic-windows/'
CLASSIC_MAC = 'https://docs.getutm.app/guides/classic-macos/'
PPC_PARTITIONS = 'https://support.apple.com/guide/disk-utility/dsku1c614201/mac'
LINUX_INSTALL = 'https://www.debian.org/releases/bookworm/amd64/ch03s01.en.html'


def guide_for(meta):
    ident, name, arch = meta['id'], meta['name'], meta['architecture']
    arm = arch == 'aarch64'
    arch_label = 'ARM64 / aarch64' if arm else ('x86_64 / amd64' if arch == 'x86_64' else 'x86 / i386')
    english_name = name
    zh, en, refs = [], [], [UTM_DRIVES]
    media_policy = ''
    if ident == 'macos-12-plus-apple-aarch64':
        english_name = 'macOS 12 Monterey+ / Apple Virtualization'
        zh = [
            '在 Apple Silicon、macOS 13+ 上使用本创建包：解压后运行 Create.command，选择与宿主兼容的 macOS 12+ IPSW；也可在 UTM 新建向导选择“虚拟化 → macOS 12+”。',
            '由 UTM 新建实例和空白磁盘，在 UTM 中打开这个新实例并确认恢复安装。IPSW 兼容性由 UTM 和宿主判断，不保证任意旧版或新版 IPSW 都可安装。',
            '等待恢复安装完成，再按 macOS 设置助理配置语言、账户等；安装过程中不要中断或移除 IPSW 源文件。普通全新恢复安装不需要另挂 Intel macOS ISO 或 OpenCore。',
            'IPSW 是恢复输入，不是虚拟光驱，无需按 ISO 的方式“弹出”。安装后保留新实例的系统盘、辅助存储和平台文件；只有另行挂载的客户机工具 ISO 才在用完后弹出。',
        ]
        en = [
            'On Apple Silicon with a macOS 13+ host, unzip this creation kit and run Create.command with a host-compatible macOS 12+ IPSW. Alternatively choose Virtualize → macOS 12+ in the UTM wizard.',
            'Let UTM create a fresh VM and blank disk. Open that new VM in UTM and confirm the restore installation. UTM and the host determine IPSW compatibility; arbitrary older or newer releases are not guaranteed.',
            'Wait for restoration to finish, then complete macOS Setup Assistant. Do not interrupt restoration or move its IPSW source while it is in use. A normal fresh restore does not require an Intel macOS ISO or OpenCore.',
            'An IPSW is restore input, not a virtual CD, so it has no ISO-style eject step. Retain the VM system disk, auxiliary storage and platform files. Eject any separately mounted guest-tools ISO after using it.',
        ]
        refs = ['https://docs.getutm.app/guest-support/macos/', 'https://docs.getutm.app/scripting/cheat-sheet/']
        media_policy = 'ipsw-restore-no-optical-eject'
    elif ident == 'linux-generic-apple-aarch64':
        english_name = 'Generic Linux ARM64 / Apple Virtualization'
        zh = [
            '解压 ZIP，双击其中的 .utm 导入 UTM；本完整包采用 ASIF 空盘，需 Apple Silicon 与 macOS 26+。关机状态下，在可移动驱动器挂载自备的 ARM64 UEFI Linux 安装 ISO，保留原 128 GiB ASIF 系统目标盘。',
            '启动新实例的 ISO 安装器。按发行版流程设置语言、网络和账户，选择本包空白目标盘；UEFI 安装应由安装器建立 EFI 系统分区并安装 ARM64 引导器。',
            '桌面 Live 环境需要再启动“安装到硬盘”；仅进入 Live 环境并不等于已安装。等待系统、软件包和引导器全部写入完成。',
            '在安装器提示移除介质时，或完成安装并正常关机后，弹出/清除 Linux ISO 的挂载；再从系统盘启动。运行中不能弹出时先正常关机，只移除安装介质，保留系统盘和 EFI 变量存储。',
        ]
        en = [
            'Unzip the download and double-click its .utm bundle to import it into UTM on Apple Silicon with macOS 26+; this complete bundle uses ASIF storage. While shut down, attach your own ARM64 UEFI Linux installer ISO to the removable drive; retain the original empty 128 GiB ASIF target.',
            'Boot the new VM into its ISO installer. Configure language, networking and accounts, selecting this bundle’s empty target disk. For UEFI, let the installer create an EFI System Partition and install an ARM64 bootloader.',
            'A desktop live session still needs its Install to Disk action; booting a live environment alone is not an installation. Wait for all system packages and the bootloader to finish writing.',
            'When the installer asks for removal, or after installation completes and the VM shuts down normally, eject or clear the Linux ISO attachment, then boot the system disk. If hot eject is unavailable, shut down first. Retain the system disk and EFI variable storage.',
        ]
        refs = ['https://docs.getutm.app/settings-apple/drive/', 'https://docs.getutm.app/guides/debian/', 'https://www.debian.org/releases/bookworm/arm64/install.en.pdf']
        media_policy = 'linux-eject-after-install'
    elif ident == 'windows-3-11-i386':
        zh = [
            '先用自备的 MS-DOS 安装软盘启动，在本包空白硬盘上建立 FAT16 活动主分区并安装 DOS；按提示更换 DOS 软盘，DOS 完成后弹出软盘，从硬盘启动。',
            '把 Windows 3.11 第一张安装软盘挂到 Floppy 软驱，执行 A:\\SETUP；若文件来自光盘或已复制的目录，先确认 DOS 已加载光驱驱动与 MSCDEX，再进入实际安装目录执行 SETUP。',
            '按安装器要求更换 Windows 软盘，保留模板的 PS/2 输入与 VGA 兼容显示设置，选择适合安装版本的驱动。',
            '安装全部完成后退出安装器，弹出最后一张安装软盘/光盘，从 DOS 硬盘启动并输入 WIN。若鼠标不响应，使用 UTM 工具栏捕获输入。',
        ]
        en = [
            'Boot your own MS-DOS installation floppy, create an active FAT16 primary partition on the blank target, and install DOS. Swap DOS disks as prompted. When DOS is installed, eject the floppy and boot the hard disk.',
            'Mount Windows 3.11 Setup Disk 1 in the Floppy drive and run A:\\SETUP. For files on a CD or copied directory, first load the DOS CD-ROM driver and MSCDEX when needed, then run SETUP from the actual source directory.',
            'Swap Windows disks when prompted. Keep the preset PS/2 input and VGA-compatible display, selecting drivers appropriate for the Windows edition.',
            'Once setup is completely finished, exit it and eject the last installation floppy or CD. Boot DOS from the hard disk and type WIN. Use the UTM capture-input toolbar control if the mouse does not respond.',
        ]
        refs += [CLASSIC_WINDOWS]
        media_policy = 'dos-then-windows-floppy-swap'
    elif ident in {'windows-95-i386', 'windows-98se-i386', 'windows-me-i386'}:
        label = {'windows-95-i386': 'Windows 95', 'windows-98se-i386': 'Windows 98 SE', 'windows-me-i386': 'Windows Me'}[ident]
        fmt_zh = 'Windows 95 原版使用 FAT16；为兼容不同版本，可先建立不超过 2 GiB 的 FAT16 活动主分区。' if ident == 'windows-95-i386' else f'{label} 可使用 FAT32；用对应版本的启动环境进行分区和格式化。'
        fmt_en = 'Original Windows 95 uses FAT16; an active FAT16 primary partition of no more than 2 GiB is a compatible starting point across editions.' if ident == 'windows-95-i386' else f'{label} supports FAT32; partition and format using a startup environment compatible with that release.'
        zh = [
            f'在 IDE CD/DVD 光驱挂载 {label} 安装 ISO。不能直接引导的光盘，需另挂兼容的启动软盘并选择带光驱支持的启动方式；Windows Me 使用兼容 Me 的启动环境。',
            f'只对空白目标硬盘执行 FDISK/FORMAT，建立活动主分区；分区后按要求重启。{fmt_zh}',
            f'确认 DOS 中的实际光驱盘符。进入光盘的安装目录后运行 SETUP（95 常见 WIN95、98 常见 WIN98、Me 常见 WIN9X 目录；以介质内容为准），开始 {label} 安装。',
            '安装器要求首次从硬盘重启时弹出启动软盘，选择硬盘启动；保留安装光盘供后续硬件检测和文件复制使用，不要重新启动安装流程。',
            '完成全部设置并进入桌面后再弹出安装 ISO。后续安装网卡/声卡驱动若要求系统光盘，可临时重新挂载；使用适合此系统的驱动，旧版 Windows 不适用现代 SPICE 工具。',
        ]
        en = [
            f'Mount the {label} installer ISO in the IDE CD/DVD drive. If it is not bootable, attach a compatible startup floppy and choose CD-ROM support. Windows Me needs a Me-compatible startup environment.',
            f'Use FDISK/FORMAT only on the blank target and make its primary partition active; reboot after partitioning when required. {fmt_en}',
            f'Identify the actual DOS CD drive letter. Run SETUP in the installer directory on the CD (commonly WIN95 for 95, WIN98 for 98, or WIN9X for Me; inspect your media) to start {label} setup.',
            'When setup first needs to continue from the hard disk, eject the startup floppy and boot the hard disk. Leave the installation CD mounted for hardware detection and further file copies; do not start setup again.',
            'Finish setup and reach the desktop before ejecting the ISO. Temporarily remount it if later driver installation requests system files. Use period-compatible drivers; modern SPICE tools do not support these old Windows releases.',
        ]
        refs += [CLASSIC_WINDOWS, 'https://wiki.qemu.org/Documentation/GuestOperatingSystems/Windows95']
        media_policy = 'eject-startup-floppy-keep-cd-through-setup'
    elif ident == 'windows-nt4-i386':
        zh = [
            '保持传统 BIOS、IDE 硬盘与光驱。把 NT 4.0 x86 安装 ISO 设为“CD/DVD (ISO) 映像”；不要把只读 ISO 设成普通硬盘。先尝试从可启动的 NT 光盘引导。',
            '光盘不可启动时，可使用与光盘匹配的三张 NT 安装启动软盘，或先在目标盘安装 DOS。本包 2 GiB 目标盘可准备 FAT16 活动主分区；DOS 中须加载 ATAPI 光驱驱动和 MSCDEX。',
            'DOS 路线：确认光驱可读后运行 D:\\I386\\WINNT /B（D: 仅为示例）。/B 将后续启动文件放到硬盘；在继续安装时保留已准备文件的分区，不要中途重新格式化它。直接光盘/NT 软盘路线则按安装器选择目标分区。',
            '按 NT 安装器提示更换启动软盘。文件复制完成且要求重启时弹出软盘，从硬盘继续；安装光盘保留到图形安装阶段及全部文件复制结束。',
            '进入 NT 桌面后弹出安装光盘，按需安装匹配 NT 4.0 的补丁和设备驱动。PS/2 鼠标通过 UTM 捕获输入使用；不要为解决光盘问题改成只读目标硬盘。',
        ]
        en = [
            'Keep legacy BIOS and the IDE hard disk/CD drive. Attach an x86 NT 4.0 ISO as CD/DVD (ISO) Image, not as a read-only hard disk. Try a bootable NT CD first.',
            'For a non-bootable CD, use the three NT Setup floppies matching that CD, or install DOS on the target first. The 2 GiB target can use an active FAT16 primary partition. DOS needs an ATAPI CD-ROM driver plus MSCDEX.',
            'DOS route: confirm CD access, then run D:\\I386\\WINNT /B, replacing D: with the actual drive. /B stages startup files on disk; retain that prepared partition rather than reformatting it during setup. CD/NT-floppy installs instead follow their partition-selection prompts.',
            'Swap NT Setup floppies when asked. Once file copying requests a reboot, eject the floppy and continue from the hard disk. Keep the NT CD mounted through GUI-mode setup and all remaining file copies.',
            'After reaching the NT desktop, eject the installation CD and install NT 4.0-compatible updates/drivers as needed. Use UTM input capture for the PS/2 mouse. The target hard disk must remain writable.',
        ]
        refs += ['https://support.dynabook.com/support/viewContentDetail?contentId=441089']
        media_policy = 'nt-dos-or-floppies-keep-cd-through-gui'
    elif ident in {'windows-2000-i386', 'windows-xp-i386', 'windows-xp-x86_64'}:
        x64 = ident == 'windows-xp-x86_64'
        zh = [
            f'挂载 {name} 对应的 '+('AMD64 / x64' if x64 else '32 位 x86')+' 可启动安装光盘，在 BIOS 引导提示时按键进入安装器；没有可启动光盘时使用与版本匹配的安装启动软盘。',
            '在文字安装界面选择本包空白 IDE 目标盘，按需创建分区，通常选择 NTFS；不要对安装光盘或其他数据盘执行格式化。随后等待文件复制。',
            '首次重启时弹出安装启动软盘；光盘仍保留。出现“Press any key to boot from CD”时不要再按键，让安装器从硬盘继续图形安装。',
            '完成地区、账户和设备配置，进入桌面后再弹出安装 ISO。驱动若要求系统光盘可临时挂回；安装与本系统及架构匹配的显示、网络、声卡驱动，不盲装现代客户机工具。',
        ]
        en = [
            f'Mount bootable '+('AMD64/x64' if x64 else '32-bit x86')+f' installation media for {name}. Press a key at the BIOS CD boot prompt. Alternatively use Setup floppies matching that exact release.',
            'In text-mode setup, select the blank IDE target, create partitions as needed and normally choose NTFS. Do not format the installation CD or another data disk. Wait for copying to complete.',
            'At the first restart, eject any Setup floppy but keep the CD mounted. Do not press a key at the next “Press any key to boot from CD” prompt; continue GUI-mode setup from the hard disk.',
            'Finish regional, account and device setup and reach the desktop before ejecting the ISO. Remount it if a driver needs system files. Use display/network/audio drivers matching this OS and architecture rather than installing modern guest tools indiscriminately.',
        ]
        if x64:
            zh.append('此 x86_64 模板可启动 32 位 XP 介质，但这不代表 XP x64 已验证；安装 XP x64 时须使用真正的 x64 介质和 x64 驱动。')
            en.append('Booting 32-bit XP media with this x86_64 preset does not validate XP x64. An XP x64 installation needs actual x64 media and x64 drivers.')
        refs += [CLASSIC_WINDOWS, 'https://support.microsoft.com/windows']
        media_policy = 'keep-cd-through-gui-skip-second-cd-boot'
    elif ident.startswith('windows-'):
        modern = ident.startswith(('windows-10-', 'windows-11-'))
        win11 = ident.startswith('windows-11-')
        zh = [
            f'在 UTM 可移动 CD/DVD 光驱中挂载 {name} 的 {arch_label} 安装 ISO，保持模板原有 BIOS/UEFI 模式。首次从光盘启动时，按提示按任意键。',
            '选择“自定义/仅安装 Windows”，只选本包空白目标盘；让安装器按当前引导方式建立系统分区并复制文件。若目标盘不可见，先核对磁盘接口并加载匹配系统/架构的存储驱动。',
            '安装中的自动重启应从 Windows Boot Manager 或目标硬盘继续，不要再次按键从 CD 启动。保留安装 ISO 至设置完成；若返回安装首页，选择硬盘启动而不是重新分区。',
            '完成首次账户、地区及网络设置并进入桌面后，在 UTM 驱动器菜单弹出安装 ISO。若系统仍在请求安装文件，先完成复制再弹出。',
            ('随后按 UTM 官方方式挂载 Windows 客户机工具，安装匹配此 Windows 和架构的驱动，按要求重启；工具安装完成后弹出工具 ISO。' if modern else '按需挂载并安装支持此 Windows 版本的设备驱动；不要使用不支持旧系统的最新工具包。驱动安装及重启完成后再弹出驱动 ISO。'),
        ]
        en = [
            f'Attach a {arch_label} installer ISO for {english_name} to the removable CD/DVD drive. Keep the preset BIOS/UEFI mode. Press a key when prompted for the initial CD boot.',
            'Choose Custom / Install Windows only, select only the blank target, and let Setup create partitions appropriate to the boot mode and copy files. If the disk is absent, check its interface and load a storage driver matching the OS and architecture.',
            'Automatic restarts must continue through Windows Boot Manager or the target disk. Do not trigger another CD boot. Keep the installer ISO until setup finishes; if the initial installer reappears, boot the disk instead of partitioning again.',
            'Finish first-run account, region and network setup and reach the desktop, then eject the installer ISO through UTM’s drive menu. If Windows still requests source files, finish that copy first.',
            ('Then mount Windows Guest Tools through UTM’s official controls, install drivers matching this Windows release and architecture, and restart when required. Eject the tools ISO after installation.' if modern else 'Install device drivers supporting this Windows release. Do not use a current tools package that no longer supports the old guest. Eject the driver ISO after its installation and required restart.'),
        ]
        if arm:
            zh.append('必须选择 ARM64 Windows 安装介质及 ARM64 驱动；x86_64 ISO 不能用于这个 ARM64 模板。网络未识别时先加载匹配的网卡驱动，再按该 Windows 版本完成联网设置。')
            en.append('Use ARM64 Windows media and ARM64 drivers; an x86_64 ISO cannot boot this ARM64 preset. If networking is missing, load a compatible NIC driver before completing that Windows release’s network setup.')
        if win11:
            zh.append('Windows 11 需满足所选版本的 CPU、TPM 与安全启动要求；先核对模板和镜像版本，不把跳过检查作为默认安装步骤。')
            en.append('Windows 11 must meet the selected release’s CPU, TPM and Secure Boot requirements. Check the preset and media version first; bypassing checks is not a default installation step.')
        if ident.endswith('qemu-dx11'):
            english_name = 'Windows 11 / experimental graphics preset'
            en[0] = en[0].replace(name, english_name)
            zh.append('图形加速为实验功能：进入桌面后使用与本 UTM 版本配套的图形驱动并按说明重启，不在基础安装完成前反复更换显示设备。')
            en.append('Graphics acceleration is experimental. After reaching the desktop, use graphics drivers paired with this UTM version and restart as instructed; do not repeatedly change display hardware during base setup.')
        refs += ['https://docs.getutm.app/guides/windows/', 'https://docs.getutm.app/guest-support/windows/'] if modern else [CLASSIC_WINDOWS]
        media_policy = 'keep-iso-until-desktop-then-eject-tools-separately'
    elif arch == 'm68k':
        zh = [
            '解压 ZIP，双击 .utm 导入 UTM 4.6.3 或更新版本。保持 m68k / Macintosh Quadra 800（q800）、64 MiB 内存和原输入设置；本包不含 Quadra 800 ROM 或安装介质。',
            '在虚拟机关机时，为预留的 BIOS 映像槽选择自己有权使用的 Quadra 800 ROM；保持映像类型 BIOS，不要把 ROM 作为光盘或系统盘。保留新建的 512 字节 PRAM 文件。',
            f'为 {name} 挂载兼容 Quadra 800 的可启动安装 CD 到 SCSI 光驱；若使用可启动的安装硬盘映像，挂载到另一个预留的 SCSI 安装盘槽。两种安装槽按实际介质选用，原始软盘集不能直接当作 ISO。',
            '从自备安装介质启动，在该版本提供的 HD SC Setup / Drive Setup 等工具中，只初始化本包 1 GiB 空白目标盘。System 7.x 使用 Mac OS Standard（HFS）和 Apple 分区图；Mac OS 8.1 为兼容和首次安装也建议先用 HFS。这里没有预格式化或预装系统。',
            '运行该版本安装器并选择新卷；有“Update Apple Hard Disk Drivers / 更新 Apple 硬盘驱动”选项时取消勾选。按照安装器提示更换光盘或安装盘，复制未完成前不要提前断开介质。',
            '全部安装完成后正常关机，在 UTM 清除安装 CD 和安装硬盘槽的介质挂载，再从系统目标盘启动；保留 ROM、PRAM 与系统目标盘，不要把它们一起移除。',
        ]
        en = [
            'Unzip and double-click .utm to import into UTM 4.6.3 or newer. Keep m68k / Macintosh Quadra 800 (q800), 64 MiB RAM and the preset input settings. The bundle contains no Quadra 800 ROM or installer media.',
            'While the VM is shut down, select your own authorized Quadra 800 ROM for the reserved BIOS image slot. Keep its BIOS image type; do not mount the ROM as a CD or system disk. Retain the newly created 512-byte PRAM file.',
            f'Attach a Quadra 800-compatible bootable {name} installation CD to the SCSI CD drive. If using a bootable installer hard-disk image instead, attach it to the separate reserved SCSI installer-disk slot. Use the slot matching your media; a floppy set is not an ISO.',
            'Boot your installer and use that release’s HD SC Setup / Drive Setup or equivalent to initialize only the new 1 GiB target. Use Mac OS Standard (HFS) with an Apple Partition Map for System 7.x; HFS is also recommended for initial Mac OS 8.1 installation and compatibility. The target is neither preformatted nor preinstalled.',
            'Run the matching installer and select the new volume. If offered, uncheck “Update Apple Hard Disk Drivers”. Swap installation media only when prompted and keep it attached until all required copying finishes.',
            'After installation completes, shut down normally and clear media from both the installer CD and installer-disk slots in UTM. Boot the target disk, retaining the ROM, PRAM and system target; do not remove them with the installation media.',
        ]
        refs = [CLASSIC_MAC, UTM_DRIVES]
        media_policy = 'm68k-own-rom-hfs-target-eject-cd-and-installer-disk-retain-pram'
    elif ident.startswith('mac-os-9-'):
        zh = [
            f'在可移动 IDE 光驱挂载可启动、适用于 PowerPC 的 {name} 安装光盘，并从光盘启动；不要使用 Intel Mac 或其他机型专用恢复盘。',
            '在光盘的 Utilities 中打开 Drive Setup，只初始化本包空白目标硬盘，使用 Mac OS Extended（HFS+）；保留适合 PowerPC 的 Apple 分区图。',
            '运行光盘安装器并选择新卷。在安装器的 Options 中取消“Update Apple Hard Disk Drivers / 更新 Apple 硬盘驱动”，再开始复制；不要提前弹出正在使用的光盘。',
            '全部安装完成后关机，在 UTM 弹出安装 ISO，或将系统硬盘的启动顺序放到光驱之前，再从硬盘启动并完成初始设置。后续需要光盘文件时可临时重新挂载。',
        ]
        en = [
            f'Mount a bootable PowerPC-compatible {name} installation CD in the removable IDE CD drive and boot it. Do not use Intel Mac media or a restore disc restricted to another machine.',
            'Open Drive Setup in the CD’s Utilities folder and initialize only the blank target as Mac OS Extended (HFS+), using the Apple partition map appropriate for PowerPC.',
            'Launch the CD installer and select the new volume. In Options, uncheck “Update Apple Hard Disk Drivers” before starting the copy. Keep the CD mounted while the installer uses it.',
            'Once all installation is finished, shut down and eject the ISO in UTM, or place the system hard disk ahead of the CD in boot order. Boot the disk and finish initial setup; remount the CD later only if needed.',
        ]
        refs += [CLASSIC_MAC, PPC_PARTITIONS]
        media_policy = 'classic-mac-uncheck-driver-update-eject-after-complete'
    elif ident == 'os-x-10-8-x86_64':
        zh = [
            '在 IDE 光驱挂载能供本配置启动的 Intel OS X 10.8 安装介质，保持原有 Penryn、UEFI/OpenCore 与 EFI-LEGACY 引导盘。启动后在引导菜单选择安装介质。',
            '打开安装器的磁盘工具，只选择新建的 64 GiB 安装目标盘，使用 GUID 分区表与 Mac OS Extended（Journaled）。不要抹掉 EFI-LEGACY.qcow2，也不要将其选为系统安装位置。',
            '关闭磁盘工具并安装到新卷。重启后根据当前阶段选择安装继续项或目标系统卷，保留安装介质，直到所有安装阶段和所需文件复制完成。',
            '进入系统设置助理/桌面后，关机并只弹出安装光盘，再通过原 EFI 引导系统盘。保留 EFI-LEGACY、OVMF 和 EFI 变量文件；这些引导组件不能随安装 ISO 一起移除。',
        ]
        en = [
            'Mount Intel OS X 10.8 installation media bootable by this preset in the IDE CD drive. Retain the original Penryn, UEFI/OpenCore setup and EFI-LEGACY boot disk. Select the installation medium in the boot menu.',
            'Open the installer’s Disk Utility and select only the new 64 GiB installation target. Use GUID Partition Table and Mac OS Extended (Journaled). Do not erase EFI-LEGACY.qcow2 or select it as the OS target.',
            'Quit Disk Utility and install to the new volume. After each restart, select the installer continuation entry or target system volume appropriate to that stage. Retain the installation medium until every stage and required copy has finished.',
            'After Setup Assistant/the desktop appears, shut down and eject only the installation CD, then boot the system disk through the original EFI setup. Retain EFI-LEGACY, OVMF and EFI variables; they are boot components, not disposable installation media.',
        ]
        refs += [PPC_PARTITIONS, 'https://www.seagate.com/support/kb/how-to-format-your-drive-mac-os-extended-journaled-on-mac-os-x-snow-leopard-to-yosemite/']
        media_policy = 'mountain-lion-eject-only-installer-retain-efi'
    elif ident.startswith('os-x-'):
        server = ident.startswith('os-x-server-')
        early = ident.startswith(('os-x-10-public-beta-', 'os-x-10-0-', 'os-x-10-1-', 'os-x-10-2-', 'os-x-server-10-0-', 'os-x-server-10-1-', 'os-x-server-10-2-'))
        fs_zh = 'Mac OS Extended（HFS+；早期版本不要套用 APFS 或新系统的格式选项）' if early else 'Mac OS Extended（Journaled / HFS+ 日志式）'
        fs_en = 'Mac OS Extended (HFS+; do not apply APFS or modern-only format choices to these early releases)' if early else 'Mac OS Extended (Journaled / HFS+)'
        zh = [
            f'挂载可启动、版本匹配的 PowerPC {name} 零售'+('服务器' if server else '')+'安装光盘到 IDE 光驱，保留本模板输入和机器类型，从光盘启动。不能用 Intel 或 Apple Silicon 安装介质替代。',
            f'从安装器菜单打开磁盘工具（具体名称以该版本为准），只初始化本包空白目标盘，使用 Apple Partition Map（APM）及 {fs_zh}，不要为 PowerPC 改成 GUID 分区。',
            '选择新卷开始安装。遇到多张安装盘时，按屏幕要求弹出当前盘并挂载指定的下一张；安装器仍需文件时不要永久断开光驱。',
            '阶段性重启从新硬盘继续，需要安装盘时保留/更换对应盘。全部安装完成后关机，在 UTM 弹出最后的安装盘，或把系统硬盘移到光驱之前，再从硬盘启动。',
            ('首次进入系统后完成 Server Assistant：按该版本要求设置管理员、主机名、网络及服务器角色；安装完需要的服务器组件后再移除相应光盘。' if server else '从硬盘进入设置助理并创建账户；按该版本提供的选项完成设置。若需要光盘中的附加组件，临时重新挂载安装盘，用完再弹出。'),
        ]
        en = [
            f'Mount bootable, version-matched PowerPC {name} retail '+('server ' if server else '')+'installation media in the IDE CD drive. Keep the preset input and machine model and boot the CD. Intel or Apple Silicon media is not interchangeable.',
            f'Open the disk utility supplied by that installer (its menu name varies by release). Initialize only the blank target with Apple Partition Map (APM) and {fs_en}. Do not switch a PowerPC target to GUID.',
            'Select the new volume and begin installation. For multi-disc sets, eject the current disc and mount the requested next disc when prompted. Do not leave the CD drive empty while setup still requires source files.',
            'Intermediate restarts should continue from the new hard disk, with the requested installation disc retained or swapped as needed. Once all installation is finished, shut down and eject the last disc in UTM, or place the system disk ahead of the CD in boot order.',
            ('Complete Server Assistant with the administrator, hostname, networking and server roles required by that release. Finish installing any required server components before removing their disc.' if server else 'Boot the disk into Setup Assistant and create an account using the choices supplied by that release. Temporarily remount installation media for optional components and eject it afterwards.'),
        ]
        if ident == 'os-x-10-1-ppc':
            zh.append('Puma 保持本模板 CUDA 输入及 4 GiB 目标盘，不套用现代 macOS 的 USB 输入、APFS 或磁盘容量建议。')
            en.append('For Puma, retain this preset’s CUDA input and 4 GiB target. Do not substitute modern macOS USB-input, APFS or disk-sizing assumptions.')
        if 'public-beta' in ident:
            zh.append('Public Beta 的日期和授权限制按原始介质说明处理；版本名称相近的正式版安装盘不能视为同一版本。')
            en.append('Follow the original Public Beta media documentation for its date and licensing limits; similarly named final-release media is a different version.')
        refs += [PPC_PARTITIONS, 'https://github.com/adespoton/utmconfigs']
        if server:refs.append('https://www.apple.com/server/docs/Worksheet_v10.4.pdf')
        media_policy = 'ppc-apm-multidisc-then-hard-disk'
    elif ident.startswith('freebsd-'):
        zh = [
            '在 CD/DVD 光驱挂载 FreeBSD 15.1 amd64 的 disc1、dvd1 或 bootonly 安装 ISO，按模板原有 BIOS/UEFI 方式启动，选择 Install 进入 bsdinstall；bootonly 需要网络下载系统。',
            '设置键盘、主机名和安装组件，确认空白目标盘，再选择适合资源的 UFS 或 ZFS 自动分区；若以 UEFI 启动，由安装器建立 EFI 引导分区。',
            '等待发行文件下载/复制完成，设置 root 密码、网络、时区和普通账户。不要把 Live CD/Shell 当成已经安装的系统。',
            'bsdinstall 完成并准备 Reboot 时弹出安装 ISO，再从系统盘启动。运行中不能弹出时完成关机后清除光驱挂载；保留系统盘及引导分区。',
        ]
        en = [
            'Attach a FreeBSD 15.1 amd64 disc1, dvd1 or bootonly installer ISO to the CD/DVD drive. Boot in the preset BIOS/UEFI mode and select Install for bsdinstall; bootonly needs networking to fetch the system.',
            'Set keyboard, hostname and components, verify the blank target, then choose UFS or ZFS automatic partitioning suitable for the available resources. For a UEFI boot, let the installer create the EFI boot partition.',
            'Wait for distribution sets to download/copy, then configure the root password, networking, time zone and a regular account. A Live CD/Shell session alone is not an installation.',
            'When bsdinstall finishes and offers Reboot, eject the installer ISO and boot the system disk. If hot eject is unavailable, finish shutting down before clearing the CD attachment. Retain the system disk and boot partitions.',
        ]
        refs = ['https://docs.freebsd.org/en/books/handbook/bsdinstall/', UTM_DRIVES]
        media_policy = 'bsd-eject-at-final-reboot'
    elif ident.startswith('openbsd-'):
        zh = [
            '在 CD/DVD 光驱挂载 OpenBSD 8.0 amd64 的 install80.iso 并启动；cd80.iso 不含完整安装集合，需要可用的软件源。',
            '在提示处选择 (I)nstall，依次设置键盘、主机名、网络、root 密码和普通账户；确认选择本包空白目标硬盘。',
            '按安装器选择适合引导方式的整盘分区及默认磁盘标签布局。使用完整 ISO 时从光盘获取安装集合；网络安装则选择可用镜像站，等待集合全部解包。',
            '看到安装完成提示后，弹出 ISO 再重启，从目标硬盘进入系统；不要在安装集合尚未读取完时弹出光盘。后续按 OpenBSD 文档处理固件与更新。',
        ]
        en = [
            'Boot an OpenBSD 8.0 amd64 install80.iso in the CD/DVD drive. The smaller cd80.iso omits the installation sets and requires an accessible package source.',
            'Choose (I)nstall and configure keyboard, hostname, networking, root password and a regular account. Confirm that the destination is this bundle’s blank hard disk.',
            'Follow the installer’s whole-disk partitioning appropriate to the boot mode and its default disklabel layout. Read sets from CD with the full ISO, or choose a reachable mirror for a network installation. Wait for extraction to finish.',
            'After the installation-complete prompt, eject the ISO and reboot from the target hard disk. Do not eject while sets are still being read. Follow OpenBSD documentation for firmware and subsequent updates.',
        ]
        refs = ['https://www.openbsd.org/faq/faq4.html', UTM_DRIVES]
        media_policy = 'bsd-eject-at-final-reboot'
    elif meta['family'] == 'Linux':
        if ident.startswith('archlinux-arm64'):
            zh = ['此历史 ARM64 条目暂停下载。Arch Linux ARM 通常按具体平台部署，不能把 x86_64 ISO 或板卡专用镜像当作此 UEFI 虚拟机的通用安装盘。', '只有先确认适用此虚拟平台的 ARM64 部署方法后，才按项目文档分区、部署根文件系统并安装可启动的 ARM64 引导器。', '完成写盘和引导器配置后移除临时安装介质，再从系统盘验证启动；当前没有将此流程标为已验证。']
            en = ['This historical ARM64 entry has no download. Arch Linux ARM uses platform-specific deployment; an x86_64 ISO or board-specific image is not a generic UEFI installer for this VM.', 'First establish a deployment method for this virtual ARM64 platform, then follow the project documentation to partition, deploy the root filesystem and install a working ARM64 bootloader.', 'Remove temporary installation media only after deployment and bootloader setup, then verify booting the system disk. This workflow has not been marked as validated.']
            refs = ['https://archlinuxarm.org/platforms']
            media_policy = 'blocked-platform-specific-no-generic-arm-iso'
        else:
            generic = ident.startswith('linux-generic-')
            english_name = ('Generic Linux / '+arch_label) if generic else name
            zh = [f'在可移动 CD/DVD 光驱挂载 {arch_label}、适用于此 UEFI/VirtIO 虚拟机的安装 ISO，保留模板引导和磁盘接口。不要使用不同架构、树莓派等板卡专用镜像或把预装 raw 磁盘当作 ISO。']
            en = [f'Mount a {arch_label} installer ISO suitable for this UEFI/VirtIO VM in the removable CD/DVD drive. Keep its boot mode and disk interface. Do not substitute another architecture, board-specific images such as Raspberry Pi, or an installed raw disk for an ISO.']
            if ident.startswith('alpine-'):
                zh += ['从 Alpine ISO 启动后以 root 登录，官方安装环境通常无初始密码；运行 setup-alpine，配置键盘、网络、密码、时区和软件源。', '在磁盘步骤确认空白目标盘，选择 sys 模式以安装持久化系统及引导器；data/none 等模式不等于完整硬盘安装。']
                en += ['Boot the Alpine ISO and log in as root; official installation media normally has no initial password. Run setup-alpine and configure keyboard, networking, password, time zone and repositories.', 'At the disk step, confirm the blank target and choose sys mode to install a persistent system and bootloader. Modes such as data/none are not a full system-disk installation.']
                refs += ['https://docs.alpinelinux.org/user-handbook/0.1a/Installing/setup_alpine.html', 'https://docs.alpinelinux.org/user-handbook/0.1a/Installing/manual.html']
            elif ident.startswith('archlinux-'):
                zh += ['从 Arch Linux x86_64 ISO 进入安装终端并按 ArchWiki 安装指南配置网络和时间；这是手工安装环境，不是自动完成安装的桌面向导。', '按指南为目标盘分区并挂载到 /mnt，安装基础系统和内核，生成 fstab 后进入 arch-chroot，设置账户与网络，并安装适用于 UEFI 的引导器。']
                en += ['Boot the Arch Linux x86_64 ISO and configure networking/time following the ArchWiki installation guide. This is a manual installation environment, not an automatically installed desktop.', 'Follow the guide to partition the target, mount it at /mnt, install the base system/kernel, generate fstab, and use arch-chroot to configure accounts/networking and install a UEFI bootloader.']
                refs += ['https://wiki.archlinux.org/title/Installation_guide']
            elif ident.startswith('debian-'):
                zh += ['在 Debian 安装菜单选择 Install 或 Graphical install，设置语言、网络和账户；netinst 需要网络才能获取未包含的软件包。', '确认空白目标盘后使用安装器分区方案，按需选择桌面/SSH 等任务；UEFI 安装保留 EFI 系统分区并让安装器安装引导器。']
                en += ['Select Install or Graphical install in the Debian menu and configure language, networking and accounts. A netinst ISO needs networking for packages not included on the medium.', 'Confirm the blank target and use installer-guided partitioning, then choose desktop/SSH tasks as needed. For UEFI, retain an EFI System Partition and let the installer install its bootloader.']
                refs += [f'https://www.debian.org/releases/{"trixie" if "13-" in ident else "bookworm"}/{"arm64" if arm else "amd64"}/']
            elif ident.startswith('ubuntu-'):
                zh += [('ARM64 可使用对应版本的 Ubuntu Server live ISO，在服务器安装器中配置网络、账户和目标盘；需要桌面时可在系统安装后按 Ubuntu 文档添加桌面环境。' if arm else '从 Ubuntu Desktop ISO 进入安装界面；若先进入 Try Ubuntu，点击 Install Ubuntu 才会安装到硬盘。配置语言、网络和账户。'), '确认空白目标盘后选择安装器的整盘/自定义分区，UEFI 安装应包含 EFI 系统分区；等待软件包与引导器安装完成。']
                en += [('For ARM64, use the matching Ubuntu Server live ISO and configure networking, accounts and the target in its installer. If desired, add a desktop afterwards following Ubuntu documentation.' if arm else 'Boot the Ubuntu Desktop installer. A Try Ubuntu live session still needs Install Ubuntu to write the hard disk. Configure language, networking and accounts.'), 'Confirm the blank target and choose guided whole-disk or custom partitioning. A UEFI installation needs an EFI System Partition. Wait for packages and the bootloader to finish installing.']
                refs += ['https://docs.getutm.app/guides/ubuntu/', 'https://ubuntu.com/tutorials/install-ubuntu-desktop']
            elif ident.startswith('fedora-'):
                zh += ['选择适用于该架构的 Fedora 安装介质，启动 Anaconda；Workstation Live 环境中需再点击安装到硬盘，Server 安装介质则进入其安装器。', '在安装目标中确认空白盘，配置分区、时区、网络和账户选项，开始安装并等待写盘完成；不要把 Live 会话当作已安装系统。']
                en += ['Use Fedora installation media for this architecture and start Anaconda. Workstation Live requires its Install to Hard Drive action; Server media starts its installer.', 'Select the blank installation target, configure partitioning, time zone, networking and account options, then begin installation and wait for writes to finish. A live session alone is not an installed system.']
                refs += ['https://docs.fedoraproject.org/en-US/quick-docs/anaconda-introduction/']
            elif ident.startswith('kali-'):
                zh += ['使用适用于此虚拟平台的 Kali Installer ISO，选择 Graphical install 或 Install；ARM64 不能改用只面向特定开发板的镜像。', '配置语言、网络和账户，确认空白目标盘后分区、选择软件集合并安装引导器；若项目没有适配此平台的安装 ISO，不把其他介质强行当 ISO 安装。']
                en += ['Use a Kali Installer ISO suitable for this virtual platform and choose Graphical install or Install. An ARM64 preset cannot use an image restricted to a specific development board.', 'Configure language, networking and accounts, partition the confirmed blank target, choose software collections and install the bootloader. If no installer ISO supports this platform, do not force an unrelated image into this workflow.']
                refs += ['https://www.kali.org/docs/installation/hard-disk-install/', 'https://www.kali.org/docs/introduction/download-official-kali-linux-images/']
            elif ident.startswith('opensuse-'):
                zh += ['选择对应架构的 Tumbleweed 安装 DVD/网络 ISO，在启动菜单选择 Installation；网络 ISO 需要软件源连接。', '按安装器设置语言、网络、系统角色和账户，确认仅使用空白目标盘，再检查分区及引导器设置并开始安装。']
                en += ['Choose a Tumbleweed installation DVD or network ISO for this architecture and select Installation in its boot menu. The network ISO requires access to repositories.', 'Configure language, networking, system role and accounts. Confirm only the blank target, review partitioning and bootloader settings, and begin installation.']
                refs += ['https://doc.opensuse.org/documentation/tumbleweed/yast_installer/']
            elif generic:
                zh += ['启动发行版的 Install/Graphical install；Live 桌面需另外选择安装到硬盘。配置语言、网络和账户，仅选择本包空白目标盘。', '按发行版安装器分区并安装引导器；UEFI 需要 EFI 系统分区，VirtIO 磁盘常显示为 vda。Arch 等手工安装须按其官方指南完成写盘与引导器；Arch Linux ARM 等无通用 ISO 的项目不能直接套用此向导。']
                en += ['Start the distribution’s Install/Graphical install action; a live desktop needs its separate Install to Disk action. Configure language, networking and accounts, selecting only this bundle’s blank target.', 'Use distribution-guided partitioning and install a bootloader. UEFI needs an EFI System Partition; a VirtIO disk often appears as vda. Manual distributions such as Arch need their official deployment/bootloader steps. Projects without a generic installer ISO, such as Arch Linux ARM, cannot simply follow a desktop wizard.']
                refs += [LINUX_INSTALL]
            else:
                raise ValueError('Linux installation guide missing: '+ident)
            zh += ['软件包和引导器全部安装成功后，按安装器提示弹出 ISO 再重启；若无法热弹出，正常关机后在 UTM 清除光驱的安装介质挂载，再从系统盘启动。不要删除目标硬盘。', '进入安装后的系统再进行更新和客户机工具配置；需要工具/驱动 ISO 时单独挂载，用完弹出。若安装完成后的重启停在黑屏，先确认安装器已结束，再关机移除 ISO 并重新启动。']
            en += ['After packages and the bootloader finish successfully, eject the ISO when prompted and reboot. If hot eject is unavailable, shut down normally, clear the CD’s installation-media attachment in UTM, then boot the system disk. Do not delete the target hard disk.', 'Configure updates and guest integration from the installed system. Mount any separate tools/driver ISO only when needed and eject it afterwards. If the final reboot stalls on a black screen, first confirm installation has finished, then shut down, remove the ISO attachment and start again.']
            media_policy = 'linux-eject-after-packages-and-bootloader'
    elif ident == 'sierra-10-12':
        zh = ['此 Sierra 配置仍暂停下载，启动问题未解决；以下仅为预期安装概览，不代表已可用。', '修复启动链后需使用匹配的 Intel Sierra 安装介质，经兼容 EFI 引导进入安装器，在空白系统目标盘使用 GUID 分区和 Mac OS Extended（Journaled），不要抹掉独立 EFI 引导卷。', '只有全部安装阶段完成后才能弹出安装 ISO；如启动依赖独立 EFI 卷，继续保留它。当前不发布未修复的配置包。']
        en = ['This Sierra entry remains blocked with no download. Its boot problem is unresolved; the following is only an intended installation outline, not a working-state claim.', 'After repairing the boot chain, use matching Intel Sierra installation media with compatible EFI. Partition only the blank OS target as GUID/Mac OS Extended (Journaled), not the separate EFI boot volume.', 'Eject the installer ISO only after all installation stages finish, retaining any EFI volume required to boot. No unrepaired package is published.']
        refs = ['https://github.com/liaovoxuan/UTM-Archive/issues']
        media_policy = 'blocked-no-download'
    else:
        raise ValueError('Installation guide missing: '+ident)
    assert len(zh) == len(en) and len(zh) >= 3
    return {'id':ident,'name':name,'englishName':english_name,'architecture':arch,'backend':meta['backend'],
            'zh':zh,'en':en,'mediaPolicy':media_policy,'references':list(dict.fromkeys(refs))}


def render_notes(meta):
    g = guide_for(meta)
    intro_zh = '请自备匹配版本与架构的安装介质；分区或格式化只针对新建的安装目标盘。'
    intro_en = 'Supply your own version/architecture-matched installation media. Partition or format only the new installation target.'
    if meta.get('delivery') == 'local-creation':
        intro_zh = '本包是本机创建预设。由 UTM 在使用者本机新建实例与空盘，再安装自备系统。'
        intro_en = 'This kit creates a fresh VM and blank disk locally through UTM, then uses your own installation media.'
    return (g['name']+'\n\n中文 · 大致安装流程\n'+intro_zh+'\n'+
            '\n'.join(f'{n}. {s}' for n,s in enumerate(g['zh'],1))+
            '\n\nEnglish · Installation overview\n'+g['englishName']+'\n'+intro_en+'\n'+
            '\n'.join(f'{n}. {s}' for n,s in enumerate(g['en'],1))+
            '\n\n参考 / References\n'+'\n'.join(g['references']))


def with_notes(config, meta):
    """Change the Notes string only; callers retain all hardware and identity fields."""
    import copy
    result = copy.deepcopy(config)
    key = 'Information' if result.get('ConfigurationVersion') == 4 else 'Info'
    result.setdefault(key,{})['Notes'] = render_notes(meta)
    return result


def source_metadata(root=ROOT):
    for pattern in ('templates/*.utm/recipe.json','archive/linux-v1/*.utm/recipe.json','presets/apple/*/recipe.json'):
        for path in sorted(root.glob(pattern)):
            yield path, json.loads(path.read_text())


def export_guides(root=ROOT):
    guides = {meta['id']:guide_for(meta) for _,meta in source_metadata(root)}
    catalog = json.loads((root/'catalog.json').read_text())
    for meta in catalog['items']:
        if meta['id'] not in guides:
            guides[meta['id']] = guide_for(meta)
    payload = {'updated':max(meta.get('updated','2026-12-06') for _,meta in source_metadata(root)),'scope':'Installation overviews; validation status is recorded separately in catalog.json.', 'guides':guides}
    (root/'docs/installation-guides.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n')
    return payload
