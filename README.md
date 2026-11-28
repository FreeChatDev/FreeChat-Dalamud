# FreeChat-Dalamud

**English** · [简体中文](#简体中文)

A Dalamud plugin that runs a game-side WebSocket server for FINAL FANTASY XIV.
Trusted clients on the same machine or LAN can receive structured chat events
and send messages or commands through the game chat box.

> Status: Phase 6 (CLI reference client, quick-start docs, conformance tests; pending live CLI check).
> The protocol is `freechat.v1`; clients are third-party/separate projects.

## Repository layout

| Path | Purpose |
|---|---|
| `proto/freechat/v1/` | Protocol source of truth (protobuf) |
| `src/FreeChat.Protocol` | Generated C# bindings, codecs, constants |
| `src/FreeChat.Server` | WSS transport, pairing, sessions, filters, replay |
| `src/FreeChat.Dalamud` | Dalamud plugin, chat capture, pairing UI |
| `src/FreeChat.Cli` | Reference CLI client for pairing/subscribe/send/decode |
| `tests/FreeChat.Server.Tests` | Server/protocol integration tests |
| `docs/` | Bilingual protocol and development documentation |
| `FreeChat.slnx` | Buildable solution (Protocol, Server, Plugin, CLI, Tests) |

## Build and test

Windows PowerShell:

```powershell
dotnet build FreeChat.slnx -c Release
dotnet test FreeChat.slnx -c Release
```

Expected: 0 warnings, 0 errors; 36 server/protocol tests pass.

## Build the plugin

```powershell
dotnet build src\FreeChat.Dalamud\FreeChat.Dalamud.csproj -c Debug
```

Output:

```
src\FreeChat.Dalamud\bin\Debug\FreeChat.Dalamud.dll
```

Load it as a Dalamud dev plugin:

1. `/xlsettings` → Experimental → Dev Plugin Locations
2. Add the DLL path above.
3. `/xlplugins` → Dev Tools → Installed Dev Plugins → enable **FreeChat**
4. Run `/freechat` to open the server window.

## Install from the plugin repository

Add this URL in `/xlsettings` → Experimental → Custom Plugin Repositories:

```
https://raw.githubusercontent.com/dev4lograthmic/FreeChat-Dalamud/plugin-repo/repo.json
```

Then install **FreeChat** from `/xlplugins`. Stable releases are tagged from
`master`; pre-releases are tagged from `dev` and appear on the testing channel.
Before the first stable release the plugin is testing-exclusive, so enable
testing for **FreeChat** in `/xlplugins`.

## Release process

- Pre-release: tag `vX.Y.Z-pre.N` (or `-rc.N`) on `dev` and push the tag.
- Stable: merge `dev` into `master`, tag `vX.Y.Z`, and push the tag.
- The first release may be a pre-release. It is published as testing-exclusive
  until the first stable release; pre-releases never touch `master`.
- Plugin versions are four-part. A stable release that follows pre-releases gets
  a higher fourth component (for example `v0.2.0` after `v0.2.0-pre.2` builds
  `0.2.0.3`) so testing users can upgrade to it.
- The tag is the source of truth; the csproj `<Version>` is only the local
  development default.

A pre-release does not need `master` at all:

```bash
git checkout dev
git tag -a v0.1.0-pre.1 -m "v0.1.0-pre.1"
git push origin v0.1.0-pre.1
```

The `release` workflow runs the tests, builds `FreeChat-<tag>.zip`, creates the
GitHub Release, and updates `repo.json` on the `plugin-repo` branch. Allow
GitHub Actions to push to `plugin-repo` (or grant the workflow a token with
write access) if branch protection is enabled.

## Build the CLI

```powershell
dotnet build src\FreeChat.Cli\FreeChat.Cli.csproj -c Release
dotnet run --project src\FreeChat.Cli -- pair --uri "<freechat://pair?...>"
```

See [CLI docs](docs/en-US/development/cli.md) and the
[API reference](docs/en-US/api/README.md).

## Current capabilities

- WSS server with self-signed ECDSA P-256 certificate and public-key pinning
- QR/deep-link-compatible pairing code, device approval, challenge-response
- Receive `ChatMessage`, `ChatMessageUnhandled`, and `LogMessage`
- Structured `ChatEvent` with raw SeString, text, styles, and link-aware chunks
  for item/map/party-finder/quest/player/status/auto-translate
- Per-connection filters, current-session replay, send rate limiting
- Linkshell names in `channel_name`; opt-in friend list and presence APIs
- Send raw text/commands via `ProcessChatBoxEntry`, with 500-byte splitting,
  command blocklist, and echo correlation
- Plugin UI: tabbed status/pairing/devices/settings/logs, QR + deep link,
  online clients, localized `en-US` / `zh-CN`, configurable blacklist and limits
- CLI reference client: pair, subscribe/replay, send, ping, decode, JSON debug
- Bilingual quick-start, error-code table, and conformance cases

## Not implemented yet

- Full multi-part acknowledgement semantics (Phase 7)
- Browser clients, relay, multi-instance (future)

## Documentation

- [English API](docs/en-US/api/README.md)
- [简体中文 API](docs/zh-CN/api/README.md)
- [Development docs](docs/en-US/development/README.md)
- [开发文档](docs/zh-CN/development/README.md)

## License

AGPL-3.0; see [LICENSE.md](LICENSE.md).

---

# 简体中文

[English](#freechat-dalamud)

一个 Dalamud 插件：在游戏进程内运行 WebSocket 服务端，让本机或局域网内的受信
客户端接收结构化聊天事件，并通过游戏聊天框发送消息/命令。

> 状态：Phase 6（CLI 参考客户端、快速开始文档、一致性测试；等待 CLI 实机检查）。
> 协议为 `freechat.v1`；客户端由第三方或独立项目实现。

## 仓库结构

| 路径 | 用途 |
|---|---|
| `proto/freechat/v1/` | 协议源文件（protobuf） |
| `src/FreeChat.Protocol` | 生成的 C# 绑定、编解码、常量 |
| `src/FreeChat.Server` | WSS 传输、配对、会话、过滤、回放 |
| `src/FreeChat.Dalamud` | Dalamud 插件、聊天采集、配对 UI |
| `src/FreeChat.Cli` | 配对/订阅/发送/解码参考 CLI |
| `tests/FreeChat.Server.Tests` | 服务端/协议集成测试 |
| `docs/` | 中英文协议与开发文档 |
| `FreeChat.slnx` | 可构建解决方案（Protocol、Server、Plugin、CLI、Tests） |

## 构建与测试

Windows PowerShell：

```powershell
dotnet build FreeChat.slnx -c Release
dotnet test FreeChat.slnx -c Release
```

预期：0 warning、0 error；36 个服务端/协议测试通过。

## 构建插件

```powershell
dotnet build src\FreeChat.Dalamud\FreeChat.Dalamud.csproj -c Debug
```

输出：

```
src\FreeChat.Dalamud\bin\Debug\FreeChat.Dalamud.dll
```

作为 Dalamud Dev Plugin 加载：

1. `/xlsettings` → Experimental → Dev Plugin Locations
2. 添加上面的 DLL 路径
3. `/xlplugins` → Dev Tools → Installed Dev Plugins → 启用 **FreeChat**
4. 运行 `/freechat` 打开服务端窗口

## 从插件仓库安装

在 `/xlsettings` → Experimental → Custom Plugin Repositories 添加：

```
https://raw.githubusercontent.com/dev4lograthmic/FreeChat-Dalamud/plugin-repo/repo.json
```

然后在 `/xlplugins` 安装 **FreeChat**。正式版从 `master` 打 tag；预发布从
`dev` 打 tag，并出现在 testing 通道。首次正式版之前插件是 testing-exclusive，
需要在 `/xlplugins` 中为 **FreeChat** 启用 testing。

## 发布流程

- 预发布：在 `dev` 上打 `vX.Y.Z-pre.N`（或 `-rc.N`）tag 并推送。
- 正式版：先把 `dev` 合并到 `master`，再打 `vX.Y.Z` tag 并推送。
- 首个版本可以是预发布。它会在首次正式版之前以 testing-exclusive 形式发布；
  预发布流程不会改动 `master` 分支。
- 插件版本为四段式。预发布之后的正式版会使用更高的第四段（例如
  `v0.2.0-pre.2` 之后的 `v0.2.0` 构建为 `0.2.0.3`），以便 testing 用户升级。
- tag 是版本号的唯一来源；csproj 里的 `<Version>` 只是本地开发默认值。

预发布完全不需要 `master`：

```bash
git checkout dev
git tag -a v0.1.0-pre.1 -m "v0.1.0-pre.1"
git push origin v0.1.0-pre.1
```

`release` workflow 会运行测试、构建 `FreeChat-<tag>.zip`、创建 GitHub Release，
并更新 `plugin-repo` 分支上的 `repo.json`。如果启用了分支保护，需要允许
GitHub Actions 推送到 `plugin-repo` 分支。

## 构建 CLI

```powershell
dotnet build src\FreeChat.Cli\FreeChat.Cli.csproj -c Release
dotnet run --project src\FreeChat.Cli -- pair --uri "<freechat://pair?...>"
```

见 [CLI 文档](docs/zh-CN/development/cli.md) 和
[API 参考](docs/zh-CN/api/README.md)。

## 当前能力

- WSS 服务端、ECDSA P-256 自签证书、公钥 pinning
- 配对码/深链接、设备确认、challenge-response
- 接收 `ChatMessage`、`ChatMessageUnhandled`、`LogMessage`
- 结构化 `ChatEvent`：原始 SeString、文本、样式，以及物品/地图/招募/任务/
  玩家/状态/自动翻译的富文本 chunks
- 每连接过滤、当前会话回放、发送限流
- `channel_name` 通讯贝名字；可选好友列表/在线状态 API
- 通过 `ProcessChatBoxEntry` 发送原始文本/命令，支持 500 字节分段、命令黑名单、echo 关联
- 插件 UI：状态/配对/设备/设置/日志标签、二维码 + 深链接、在线客户端、
  `en-US` / `zh-CN` 本地化、可配置黑名单和限流
- CLI 参考客户端：配对、订阅/回放、发送、ping、解码、JSON 调试
- 中英文快速开始、错误码表、一致性用例

## 尚未实现

- 完整多段回执语义（Phase 7）
- 浏览器客户端、relay、多实例（以后）

## 文档

- [English API](docs/en-US/api/README.md)
- [简体中文 API](docs/zh-CN/api/README.md)
- [开发文档](docs/zh-CN/development/README.md)

## 许可证

AGPL-3.0；见 [LICENSE.md](LICENSE.md)。
