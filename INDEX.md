# arc3-bench 目录索引

## 已上传 GitHub 的内容

仓库：https://github.com/Ephemeral6/arc3-agent-sandbox （public）

只上传了**框架代码本身**（源自 `archive/pilots/pilot_m0r0` 并做了路径通用化处理），
不含任何具体游戏的运行数据/日志：

```
.claude/hooks/guard.py     PreToolUse 沙盒防护 hook
.claude/settings.json      权限锁定（仅可写 scratch/，禁网络）
CLAUDE.md                  给智能体的说明文档
README.md                  项目说明（中文）
docs/使用指南.md            沙盒作用 + 配合 ARC-AGI-3 使用的完整流程
bridge/                    CLI + 三个适配器（base/local/api）
arcutil/                   objects/diff/search/hypothesis/verify/budget/frame/log
environment_files/.gitkeep runs/.gitkeep scratch/.gitkeep   占位，实际内容被 .gitignore 排除
```

以下 `archive/`、`runs/pure/` 里的所有具体游戏日志、`environment_files/`
下载的引擎源码、`scratch/` 探索脚本——**均未上传，只存在于本地**。


本次整理只做了**按用途归类到子文件夹**，未修改/删除任何文件内容。

```
archive/
  drills/    最早期的手工联调测试（drill01, drill02，都是 game_A）
  pilots/    正式批量跑之前的方法论试跑（pilot_m0r0*, pilot_tr87*, pure_tr87_pilot）
runs/
  pure/<四字母游戏代号>/r1_<timestamp>/, r2_<timestamp>/
             正式的 "pure" 批量评测，每个游戏代号对应一个具体 game_id，跑两轮
```

## runs/pure 完成情况

代号与 `game_id` 的对应关系、以及每轮的最终结果，见下表（数字取自各目录
`runs/actions.jsonl` 的最后一行，`level` 为最后一次动作所在的关卡序号，
不等同于"已通关关数"——例如 `NOT_FINISHED level 1` 表示正卡在第 2 关，
第 1 关已经过了）：

| 代号 | game_id | r1 | r2 |
|---|---|---|---|
| ar25 | game_D | **WIN**（level 8，274 步） | **WIN**（level 8，359 步） |
| cn04 | game_E | **WIN**（level 6，334 步） | NOT_FINISHED（level 4，222 步） |
| dc22 | game_F | NOT_FINISHED（level 0，250 步） | NOT_FINISHED（level 0，102 步） |
| ft09 | game_G | NOT_FINISHED（level 0，446 步） | NOT_FINISHED（level 2，545 步） |
| g50t | game_H | NOT_FINISHED（level 0，277 步） | NOT_FINISHED（level 0，262 步） |
| lf52 | game_I | NOT_FINISHED（level 1，607 步） | NOT_FINISHED（level 0，75 步） |
| ls20 | game_J | NOT_FINISHED（level 0，541 步） | GAME_OVER（level 1，861 步） |
| m0r0 | game_C | NOT_FINISHED（level 1，1258 步） | NOT_FINISHED（level 1，92 步） |
| sb26 | game_K | NOT_FINISHED（level 0，806 步） | NOT_FINISHED（level 1，851 步） |
| sc25 | game_L | NOT_FINISHED（level 0，254 步） | NOT_FINISHED（level 0，553 步） |
| su15 | game_M | NOT_FINISHED（level 1，707 步） | GAME_OVER（level 0，70 步） |
| tn36 | game_N | NOT_FINISHED（level 0，162 步） | NOT_FINISHED（level 1，1000 步） |
| tr87 | game_B | NOT_FINISHED（level 0，1014 步） | NOT_FINISHED（level 0，38 步） |
| tu93 | game_O | GAME_OVER（level 1，500 步） | NOT_FINISHED（**level 4**，2368 步） |
| vc33 | game_P | NOT_FINISHED（level 1，699 步） | NOT_FINISHED（level 2，450 步） |

**补跑结论**：13 个代号 × 2 轮 = 26 局全部已实际执行完毕（2026-07-09 补跑，
每局由独立 agent 盲玩，仅通过 `gridenv` 模块交互，未读取 `environment_files/`、
未联网）。除 ar25/cn04 外没有新的 WIN，但绝大多数游戏都摸清了核心交互机制
并有实质进展，其中 **tu93 的 r2 推进最深（level 4）**——发现了危险物有确定性
巡逻周期、可以掐点躲避的规律。各局的详细规则假设、探索脚本见对应目录下
`scratch/`，完整逐步记录见 `runs/actions.jsonl`。

未来要继续攻关某一局，直接进对应目录用
`python -c "import gridenv; f = gridenv.reset()"` 之类命令接着玩即可
（这批工作区不含 `bridge/`/`arcutil/`，只有 `gridenv.py` 这一层最简接口）。

## archive/pilots 概览

| 目录 | game_id | 有历史记录 |
|---|---|---|
| pilot_m0r0 | game_C | 1 次 run（2026-07-02） |
| pilot_m0r0_r2 | game_C | 1 次 run（2026-07-05） |
| pilot_m0r0_r3 | game_C | 1 次 run（2026-07-05） |
| pilot_tr87 | game_B | 1 次 run（2026-07-02） |
| pilot_tr87_r2 | game_B | 1 次 run（2026-07-05） |
| pure_tr87_pilot | — | 1 次 run（简化版 gridenv 流程试跑） |

## archive/drills 概览

| 目录 | game_id | 有历史记录 |
|---|---|---|
| drill01 | game_A | 4 次 run |
| drill02 | game_A | 1 次 run |
