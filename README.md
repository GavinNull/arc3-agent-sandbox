# arc3-agent-sandbox

一个用于让 Claude Code 智能体游玩 [ARC-AGI-3](https://arcprize.org/arc-agi/3/)
网格谜题游戏的沙盒化基准测试工作区：智能体只能通过 CLI 桥接层与游戏交互，
从观察到的网格差异中归纳游戏规则，并记录每一步动作以供事后分析——不联网、
不偷看游戏源码。

## 目录结构

```
CLAUDE.md              交给智能体的说明文档（命令速查）
bridge/                 与 ARC-AGI-3 引擎对接的 CLI + 适配器
  play.py               入口：open / state / act / batch / reset / ...
  adapter_base.py        适配器接口
  adapter_local.py       本地（离线）引擎适配器
  adapter_api.py         远程 ARC API 适配器（计分正式跑）
arcutil/                供智能体自己推理用的纯函数工具库
  objects.py              连通域/对象追踪
  diff.py                 逐帧差异对比
  search.py                在假设的 step 函数上做 BFS/A* 搜索
  hypothesis.py            假设接口（id/scope/mask()/step()）
  verify.py                基于历史回放的假设验证
  budget.py, frame.py, log.py
.claude/
  settings.json           权限锁定（仅可写 scratch/，禁网络）
  hooks/guard.py           PreToolUse 兜底防护：拦截对受保护路径的写入
                          或联网尝试
environment_files/       （已 gitignore）首次运行时下载的游戏引擎源码
runs/                    （已 gitignore）每次运行的动作日志
scratch/                 （已 gitignore）智能体唯一可写的目录
```

## 工作原理

1. `python bridge/play.py open <game_id> --backend local` 打开一局游戏，
   新建一次 run。
2. 智能体通过 `act ACTION1..5` / `act click R C` 探索，每步都能读到变化摘要
   （对象的 moved/added/removed/recolored）。
3. 智能体对游戏规则形成假设，可用
   `python -m arcutil.verify <run_dir> <hyp_dir>` 对历史回放做验证，也可以
   用 `batch plan.txt --guard H` 在批量执行时按假设逐步校验、失配即停。
4. 每一步动作都会追加写入 `runs/<game>/<timestamp>/transitions.jsonl`，
   保证每次 run 都可完整回放、可审计。

需要 `arc-agi` / `arcengine` 包（ARC Prize Foundation 出品，MIT 协议）——
本仓库未内置，安装方式见 https://github.com/arcprize。

## 沙盒机制

`.claude/settings.json` 限制智能体只能写入 `scratch/`，并直接禁用
`WebFetch`/`WebSearch`。`.claude/hooks/guard.py` 是这些规则之外的一道
PreToolUse 兜底防护：任何对 `scratch/` 以外路径的写入，或任何联网尝试，
都会被拦截，同时把这次 run 标记为 `runs/CONTAMINATED`（对于读取/联网的
尝试则只记录到 `runs/ATTEMPTS.log`，不会终止 run）。正是这套机制保证了
智能体只能靠"玩"来学会游戏规则，从而让各次 run 的结果可比。

## 许可

本仓库中的框架代码（`bridge/`、`arcutil/`、hooks）未附带上游许可证——
在仓库所有者添加许可证之前，视为保留所有权利。ARC-AGI-3 引擎本身
（`arc-agi`/`arcengine`，以及 `environment_files/` 下的任何游戏源码）由
ARC Prize Foundation 以 MIT 协议发布，未包含在本仓库中。
