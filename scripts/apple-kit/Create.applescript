-- UTM Archive: create a new VM only; never look up or modify an existing VM.
on run argv
    set kitDirectory to item 1 of argv
    set profilePath to kitDirectory & "/hardware-profile.plist"
    set guestOS to do shell script "/usr/bin/plutil -extract GuestOS raw -o - " & quoted form of profilePath
    set diskMiB to (do shell script "/usr/bin/plutil -extract DiskMiB raw -o - " & quoted form of profilePath) as integer
    set vmLabel to "UTM Archive " & guestOS & " " & (do shell script "/usr/bin/date +%Y%m%d-%H%M%S")
    if (do shell script "/usr/bin/uname -m") is not "arm64" then error "This ARM64 preset requires an Apple Silicon Mac. 此预设需要 Apple Silicon Mac。"
    if guestOS is "macOS" then
        set installImage to choose file with prompt "选择兼容此 Mac 的 macOS 12+ IPSW / Choose a compatible macOS 12+ IPSW" of type {"ipsw"}
    else
        set installImage to choose file with prompt "选择 ARM64 UEFI Linux ISO / Choose an ARM64 UEFI Linux ISO" of type {"iso"}
    end if
    tell application "/Applications/UTM.app"
        with timeout of 600 seconds
            if guestOS is "macOS" then
                set createdVM to make new virtual machine with properties {backend:apple, configuration:{name:vmLabel, os:macOS, macRecoveryIpsw:installImage, memory:8192, cpu cores:4, drives:{{guest size:diskMiB}}, displays:{{dynamic resolution:true}}}}
            else
                set createdVM to make new virtual machine with properties {backend:apple, configuration:{name:vmLabel, os:linux, memory:8192, cpu cores:4, drives:{{removable:true, source:installImage}, {guest size:diskMiB}}, displays:{{dynamic resolution:true}}}}
            end if
            set newPath to POSIX path of (file of createdVM)
        end timeout
    end tell
    do shell script "/usr/bin/osascript -l JavaScript " & quoted form of (kitDirectory & "/Apply-profile.js") & " " & quoted form of (newPath & "/config.plist") & " " & quoted form of profilePath
    tell application "/Applications/UTM.app"
        reload configuration createdVM
        activate
    end tell
    if guestOS is "macOS" then
        display dialog "新的 macOS 虚拟机已创建，尚未安装系统。在 UTM 中打开这个新实例并确认 IPSW 安装。\n\nNew macOS VM created, with no OS installed. Open this new VM in UTM and confirm the IPSW installation.\n\n" & vmLabel buttons {"OK"} default button "OK"
    else
        display dialog "新的 Linux 虚拟机已创建，ISO 已挂载。在 UTM 中启动这个新实例安装系统。\n\nNew Linux VM created with your ISO mounted. Start this new VM in UTM to install Linux.\n\n" & vmLabel buttons {"OK"} default button "OK"
    end if
    return newPath
end run
