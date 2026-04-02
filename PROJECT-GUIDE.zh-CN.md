# MTKClient 项目导读与 macOS 运行指南

这份文档是基于当前仓库代码整理出来的中文说明，目标不是重复 README，而是把这个项目的用途、内部结构、常见工作流，以及在 mac 上怎么真正跑起来，用更直白的方式讲清楚。

## 先用一句话理解这个项目

`mtkclient` 是一个面向联发科设备的底层通信工具。

它能做的事情包括：

- 识别并连接 MTK 设备的 `Preloader` / `BROM` 阶段
- 在需要时尝试利用公开 payload / exploit 绕过部分限制
- 上传 DA（Download Agent）
- 读取分区、备份整机闪存、写入镜像、擦除分区
- 处理一些高级动作，比如 `vbmeta` 修补、`seccfg` 解锁、读 efuse、生成硬件密钥等

如果你把它理解成“给联发科设备做底层读写和调试的一把瑞士军刀”，这个方向基本就是对的。

## 这个项目不是什么

它不是“一键刷机工具”。

它更像一个面向研究、修复、备份、解锁、调试的底层工具箱，所以：

- 功能很强
- 风险也很高
- 用错命令可能直接把设备刷坏、清空数据，甚至让设备变砖

第一次使用时，建议永远先做备份，不要一上来就写分区。

## 它大概是怎么工作的

把项目主流程简化后，可以理解成下面 4 步：

1. 电脑先通过 USB 和设备的 `Preloader` 或 `BootROM` 建立握手。
2. 工具识别芯片型号、硬件配置、安全状态，比如 `SBC`、`SLA`、`DAA`。
3. 如果设备受保护，工具会按芯片和模式选择 payload / exploit / preloader / loader。
4. 成功进入可操作状态后，再执行真正的读、写、擦除、解锁等命令。

对应到代码里，主线非常清楚：

- `mtk.py`
  负责命令行参数解析，是 CLI 入口。
- `mtkclient/Library/mtk_main.py`
  负责把命令分发到各个功能模块。
- `mtkclient/Library/mtk_class.py`
  负责把 `Port`、`Preloader`、`DAloader` 这些核心对象组织起来。
- `mtkclient/Library/mtk_preloader.py`
  负责和设备做握手、读硬件信息、进入后续阶段。
- `mtkclient/Library/pltools.py`
  负责 payload / exploit 相关逻辑。
- `mtkclient/Library/DA/mtk_da_handler.py`
  负责 DA 阶段的实际读写、擦除、挂载、vbmeta、seccfg 等动作。

所以从使用角度看，可以把它理解成：

- `mtk.py` 负责“接命令”
- `Preloader/BROM` 负责“接上设备”
- `PLTools` 负责“必要时打开门”
- `DA` 负责“真正读写闪存”

## 仓库结构怎么读

如果你第一次看这个仓库，建议优先关注这些目录和文件：

- `mtk.py`
  命令行主入口。
- `mtk_gui.py`
  图形界面入口。
- `mtkclient/Library/`
  项目的核心逻辑基本都在这里。
- `mtkclient/config/`
  芯片配置、USB 识别信息、payload 路径等都在这里。
- `mtkclient/Loader/`
  各种 DA loader 和预置 preloader 文件。
- `mtkclient/payloads/`
  各芯片或通用 payload 二进制。
- `mtkclient/gui/`
  GUI 相关代码，读写分区窗口也在这里。
- `Tools/`
  一些研究和辅助脚本。
- `src/stage1/`
  stage1 payload 的源码和构建说明，更偏研究开发用途。
- `mtk_api.py`
  一个最小化的 Python API 使用示例。
- `mtk_iot_api.py`
  面向 IoT 设备的简单示例。

## 命令行和 GUI 的关系

这个项目有两个入口：

- CLI：`mtk.py`
- GUI：`mtk_gui.py`

它们不是两套独立逻辑。

GUI 本质上也是调用同一套底层库，所以：

- CLI 功能最完整
- GUI 更适合做基础读写、分区操作、解锁和密钥导出
- 遇到复杂问题时，最终往往还是要回到 CLI

## 最常见的命令分类

看源码后，最常用的命令基本可以分成这几类：

- 信息查看
  - `printgpt`
  - `gettargetconfig`
  - `logs`
  - `da efuse`
- 读取
  - `r` 读取分区
  - `rl` 读取全部分区到目录
  - `rf` 读取整机闪存
  - `ro` / `rs` 按偏移或扇区读取
- 写入
  - `w` 写分区
  - `wl` 批量写目录中的分区
  - `wf` 写整机闪存
  - `wo` 按偏移写入
- 擦除
  - `e`
  - `es`
  - `ess`
- 高级动作
  - `payload`
  - `stage`
  - `plstage`
  - `da vbmeta`
  - `da seccfg unlock`
  - `da generatekeys`
- 批处理
  - `script`
  - `multi`

## 哪些文件最值得你继续深读

如果你想真正看懂这个项目，推荐按这个顺序读：

1. `mtk.py`
2. `mtkclient/Library/mtk_main.py`
3. `mtkclient/Library/mtk_class.py`
4. `mtkclient/Library/mtk_preloader.py`
5. `mtkclient/Library/DA/mtk_da_handler.py`
6. `mtkclient/Library/pltools.py`

这样读的好处是：先看入口，再看连接，再看真正执行读写的部分，路径最顺。

## 设备连接时，你脑子里应该有的模型

实际用的时候，很多人卡住是因为没有区分下面几种状态：

- `Preloader 模式`
  一般是不按键，关机后直接插线。
- `BROM 模式`
  一般是关机后按住音量上或音量下，再插线。
- `DA 模式`
  是工具已经把 DA 上传成功之后进入的工作阶段。

简单理解：

- 连不上设备，问题多半在 `Preloader/BROM` 阶段
- 连上了但读写失败，问题多半在 `DA`、loader、preloader 或安全限制

## 对新款芯片要特别注意

仓库 README 已经特别点名这类芯片：

- `MT6781`
- `MT6789`
- `MT6855`
- `MT6886`
- `MT6895`
- `MT6983`
- `MT8985`

对这类设备，不要默认认为“BROM 漏洞 + 通用 payload”一定能走通。

更现实的理解是：

- 它们更依赖有效的 `--loader`
- 常常要走 `preloader mode`
- 有些还要求设备是 `UNFUSED`
- 如果设备同时启用了更严格的验证，公开方案未必可用

如果你的设备就在这个名单里，排查方向要优先看 `loader` 和 `preloader`，不要把时间全花在旧 exploit 上。

## macOS 上怎么运行这个项目

下面是更贴近当前仓库状态的一套安装方式。

### 1. 先装系统依赖

建议先装：

- Homebrew
- Python 3.11
- `libusb`
- `openssl`

如果你之后想用 `fs` 这个 FUSE 挂载功能，再额外安装 `macFUSE`。

命令如下：

```bash
xcode-select --install
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
brew install python@3.11 libusb openssl
```

如果你要用 `mtk.py fs`，再装：

```bash
brew install --cask macfuse
```

说明：

- `libusb` 是 USB 通信的关键依赖。
- `macFUSE` 只对 `fs` 挂载功能重要，不是最基本的读写必需品。

### 2. 克隆项目

```bash
git clone https://github.com/bkerler/mtkclient
cd mtkclient
```

### 3. 创建虚拟环境

推荐直接在项目根目录创建：

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip setuptools wheel
```

如果你机器上 `python3.11` 不存在，但 `python3` 指向的是 3.11，也可以把命令里的 `python3.11` 换成 `python3`。

### 4. 安装 Python 依赖

这个项目当前的依赖信息分散在两个地方：

- `pyproject.toml`
- `requirements.txt`

所以建议两条都执行：

```bash
pip install -r requirements.txt
pip install -e .
```

这样做的好处是：

- `requirements.txt` 里的研究/逆向依赖也会一起装上
- `pip install -e .` 会把项目以开发模式安装，直接生成 `mtk` 和 `mtk_gui` 命令

### 5. 先做一次最小验证

```bash
python mtk.py --help
```

如果你用了 `pip install -e .`，也可以试：

```bash
mtk --help
```

如果 GUI 依赖正常，再试：

```bash
python mtk_gui.py
```

或者：

```bash
mtk_gui
```

## 在 mac 上我建议的实际使用顺序

第一次不要急着写分区，建议照这个顺序来：

1. 先启动 CLI 或 GUI。
2. 把手机完全关机。
3. 先试 `BROM` 连接。
4. 如果不通，再试 `Preloader` 连接。
5. 先执行只读命令确认连接正常。
6. 先备份 `gpt`、`boot`、`vbmeta`，再考虑写入。

## 第一次连机，最稳妥的命令

### 先看帮助

```bash
python mtk.py --help
```

### 先读取 GPT

```bash
python mtk.py printgpt
```

### 先备份 boot 和 vbmeta

```bash
python mtk.py r boot,vbmeta boot.img,vbmeta.img
```

### 读全部分区到目录

```bash
python mtk.py rl backup
```

### 如果只是想试 GUI

```bash
python mtk_gui.py
```

## 推荐你优先记住的几个命令

读取分区：

```bash
python mtk.py r boot boot.img
```

读取整机闪存：

```bash
python mtk.py rf flash.bin
```

写入分区：

```bash
python mtk.py w boot boot.img
```

擦除分区：

```bash
python mtk.py e metadata,userdata
```

修补 vbmeta：

```bash
python mtk.py da vbmeta 3
```

解锁 bootloader：

```bash
python mtk.py da seccfg unlock
```

重启设备：

```bash
python mtk.py reset
```

## 如果设备需要指定 preloader 或 loader

某些设备不指定这些文件会失败。

两个常见参数：

- `--preloader`
  给工具提供适合你设备的 preloader，用于 DRAM 或某些 preloader/BROM 场景。
- `--loader`
  给工具提供有效的 DA loader，常见于新款或更严格的设备。

示例：

```bash
python mtk.py printgpt --preloader mtkclient/Loader/Preloader/你的_preloader.bin
```

```bash
python mtk.py printgpt --loader mtkclient/Loader/MTK_DA_V6.bin
```

如果你已经知道自己的设备属于 V6 协议那类机型，优先考虑 `--loader`。

## 用 GUI 能做什么

从代码上看，GUI 主要覆盖这些事情：

- 查看连接状态和设备信息
- 读选中的分区
- 写选中的分区
- 擦除选中的分区
- 导出整机、`boot1`、`boot2`、`rpmb`
- 生成密钥
- 做 `seccfg` 解锁/上锁

也就是说，GUI 适合“看着点选完成基础任务”，CLI 更适合复杂参数和高级调试。

## 常见报错和排查思路

### 1. `ModuleNotFoundError`

通常说明虚拟环境没激活，或者依赖没装全。

先确认：

```bash
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

### 2. 设备连不上，握手失败

优先排查：

- 手机是否完全关机
- USB 线是否可靠
- 是否经过 Hub
- 是否该按住音量键进入 BROM
- 设备其实需要的是 Preloader 模式而不是 BROM

### 3. `usb` 或 backend 找不到

先确认 Homebrew 的 `libusb` 是否装好了：

```bash
brew list libusb
```

如果没有，执行：

```bash
brew install libusb
```

当前仓库里我已经顺手修正了一处 macOS 下 `libusb` 库名识别的问题，让它在 mac 上优先查找 `libusb-1.0.dylib`，比原来直接写死 `.so` 更合理。

### 4. GUI 启动失败

一般先看这两个依赖：

- `pyside6`
- `shiboken6`

重新安装：

```bash
pip install pyside6 shiboken6
```

### 5. `fuse` 相关报错

如果你没有使用 `mtk.py fs`，这个问题通常不影响基本读写。

如果你要用挂载功能，再去安装 `macFUSE`。

## 我对这个项目的通俗结论

如果你只是想快速理解这个仓库，可以记住下面这几句话：

- 它的核心不是“刷机包管理”，而是“和联发科底层启动链路打交道”。
- CLI 是真正的主入口，GUI 只是共享同一套底层能力的图形壳。
- 真正关键的不是会不会敲命令，而是你是否搞清楚设备当前处在 `Preloader`、`BROM` 还是 `DA`。
- 对新芯片来说，`loader` / `preloader` 往往比“老漏洞”更重要。
- 第一次上手最应该做的不是写入，而是先连通、先识别、先备份。

## 你接下来最值得做的事

如果你准备真正开始上手，我建议按这个顺序：

1. 在 mac 上先把虚拟环境和依赖装好。
2. 用 `python mtk.py --help` 确认 CLI 正常。
3. 用 `python mtk_gui.py` 确认 GUI 正常。
4. 接设备后先跑 `printgpt` 或读取 `boot` 分区。
5. 成功备份后，再决定是否进一步写入、解锁或修补。

## 额外说明

这份说明主要是按 Git 已跟踪的主项目文件整理的。

你当前工作区里根目录还有 `bypass.js` 和 `bypass.js.bak.js` 两个未跟踪文件，它们不属于 `mtkclient` 的主入口和核心运行链路，所以这里没有把它们算进项目主结构说明里。
