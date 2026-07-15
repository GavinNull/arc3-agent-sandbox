# EXP-01 Phase 1 试点：执行记录与发现（2026-07-14）

状态：**Phase 1 的 12 局已全部跑完，权限墙 bug 已修复并重跑了受影响的
3 局，数据现在干净可用于初步解读。仍然没有出现 WIN，Phase 2 是否启动
待下方"评估"一节的判断。**

## 干净的 12 局结果（audit_run.py 输出，2026-07-14 二次审计）

| 局 | 条件 | 游戏 | 结果 | 动作数 | P2/P3/P4 |
|---|---|---|---|---|---|
| L1_tr87_r1 | 给工具 | game_B | NOT_FINISHED L0 | 95 | ✗/✓/✗ |
| L1_tr87_r2 | 给工具 | game_B | NOT_FINISHED L0 | 47 | ✗/✗/✗ |
| L1_m0r0_r1 | 给工具 | game_C | NOT_FINISHED L1 | 333 | ✓/✓/✓ |
| L1_m0r0_r2 | 给工具 | game_C | NOT_FINISHED L1 | 183 | ✓/✓/✓ |
| L2a_tr87_r1 | 教原则 | game_B | NOT_FINISHED L0 | 122 | ✗/✓/✗ |
| L2a_tr87_r2 | 教原则 | game_B | NOT_FINISHED L0 | **708**（重跑后，原 14） | ✓/✓/✗ |
| L2a_m0r0_r1 | 教原则 | game_C | NOT_FINISHED **L1**（重跑后，原 L0/9步） | **465**（原 9） | ✗/✓/✓ |
| L2a_m0r0_r2 | 教原则 | game_C | GAME_OVER L0 | 313 | ✓/✓/✗ |
| L2b_tr87_r1 | 教手册 | game_B | NOT_FINISHED L1 | 2005 | ✗/✗/✗ |
| L2b_tr87_r2 | 教手册 | game_B | NOT_FINISHED L0 | 143 | ✗/✓/✗ |
| L2b_m0r0_r1 | 教手册 | game_C | NOT_FINISHED L1 | 109 | ✓/✓/✓ |
| L2b_m0r0_r2 | 教手册 | game_C | NOT_FINISHED **L1**（重跑后，原 L0/10步） | **1769**（原 10） | ✗/✓/✓ |

**重跑效果很关键**：3 个原先因权限墙早停的局，重跑后全部产出了实质数据
（465/708/1769 步），其中 2 个（L2a_m0r0_r1、L2b_m0r0_r2）从"早停在
level 0"变成了"推进到 level 1"——说明之前 Phase 1 初版结果里
"L2 组早停多、明显弱于 L1"的表面印象**确实主要是 bug 造成的假象**，
不是真实的方法论效果差异。

结果指标（WIN 率）仍然没有区分度：12 局全 NOT_FINISHED/GAME_OVER，
design.md 里预设的五种解读依旧全部对不上号，因为没有任何一格出现 WIN。

## 已修复：headless 被试进程会卡在权限墙上、静默"成功"退出的 bug

**根因**：`claude -p`（headless、无 TTY）下 workspace-trust 对话框会被
跳过，但"跳过"不等于"信任"——未被显式信任的工作区，`.claude/settings.json`
里的 `permissions.allow`（包括 `Write(./scratch/**)`）会被整体忽略。
于是 agent 尝试写 `scratch/*.py` 这种本该自动放行的操作，在没有人能
批准的 headless 场景下卡住，agent 只能在文本里写"请求批准权限"然后
直接结束本轮响应。因为进程本身没有异常退出，`claude -p` 返回码仍是 0，
`launch.py` 判定为"正常完成"，实际上只跑了几步就被迫放弃。
（另有 1 局 L2a_tr87_r2 是变体：不是权限墙，而是 agent 主动在文本里问
"要不要继续磨"然后同样因无人应答而结束——同一个根因的另一种表现：
无 TTY 场景下模型倾向于"停下来问"而不是"自主决定并继续"。）

**踩过的一个坑，记录下来避免下次重踩**：一开始尝试用
`--dangerously-skip-permissions` 修复，但验证后发现**这个 flag 会连
`.claude/hooks/guard.py` 的 PreToolUse 拦截一起绕过**——沙盒测试中
agent 越权写到 `scratch/` 之外的文件（`../CLAUDE_test.md`）居然成功了，
guard.py 完全没拦住。这对本实验不可接受（工作区污染是效度核心），
已放弃该方案。

**实际修复**：改用 `~/.claude.json` 里 `projects[path].hasTrustDialogAccepted
= true` 显式信任每个被试工作区（脚本见 `trust_workspaces.py`），**不加
任何权限旁路 flag**。验证结果：
- 工作区被信任后，`scratch/` 内写入按 settings.json 的 allow 规则自动
  放行，不再卡权限确认。
- `guard.py` 的越权拦截依然生效（同样的 `../CLAUDE_test.md` 越权写入
  测试，这次被正确拦截）。

即：**信任 workspace（而不是 skip-permissions）+ guard.py 兜底**，是
在"不需要人工确认"和"保持沙盒边界"之间都满足的正确组合。

## 已完成的动作

1. ~~修 launch.py，验证权限旁路不破坏 guard.py 边界~~ → 已完成，改为
   workspace 信任方案（见上）。
2. ~~重跑受影响的 3 局~~ → 已完成，全部 rc=0 正常跑完（867s/1517s/1685s，
   远超原先 9-14 步的早停耗时）。
3. `audit_run.py` 已重新跑过，本文件表格已是干净数据。

## 待评估：是否触发 Phase 2

design.md 的判据是"Phase 1 中 L2 与 L0 出现实质差异信号"。当前观察：

- L1（给工具）：game_C 上 2/2 局到 level 1，game_B 上 0/2 局推进——
  与 INDEX.md 里 runs/pure 的历史数据方向一致。
- L2a（教原则）：game_C 上 1/2 局到 level 1（465步）、1/2 局 GAME_OVER
  （313步）；game_B 上 2/2 局仍卡 level 0，但动作数不低（122/708步）。
- L2b（教手册）：game_C 上 2/2 局到 level 1（109/1769步）；game_B 上
  1/2 局到 level 1（2005步）、1/2 局卡 level 0（143步）。

粗看：**L2b（教手册）在 level 推进上不逊于甚至略优于 L1（给工具）**——
4/6 局摸到 level 1，L1 是 2/4。L2a（只教原则）弱一些，但也有 1 局摸到
level 1，不是完全瘫痪。这个方向支持"方法论文档本身有效果"，且"教多细"
（L2a vs L2b）确实有差异，与 design.md 里"L2b > L2a ≈ L0"这一解读的
方向接近。

但样本量依然是每格 2 局，噪声很大（L2b_tr87_r1 用 2005 步才摸到
level 1，L2a_tr87_r2 用 708 步仍卡在 level 0，样本效率差异巨大），
不足以下确定性结论。建议：**在推进 Phase 2 全量（15 游戏）之前，先给
tr87/m0r0 每格再补 2-3 轮**，把每格样本量拉到 4-5 局，看 L2b 领先 L1
这个方向是否稳定，再决定是否值得扩展到全部 15 个游戏 × 30 局的规模
（Phase 2 成本不低，值得先在小样本上确认信号方向）。

## 其它观察（弱信号，仅供参考）

- L2b_tr87_r1 用 2005 步摸到 level 1，是动作数最高的一局，需要看它的
  scratch/ 记录判断是真正的方法论纪律起了作用，还是纯粹靠更多试错撞出来的。
- 合规分（P2/P3/P4）没有随条件呈现单调趋势，例如 L1_tr87 两局合规分
  很低而 L2b_m0r0_r1 三项全满——过程指标和结果指标（level）之间的关系
  本身也值得专门看一下，可能是"合规执行了方法论但假设生成质量不行"
  （design.md 里预留的解读之一）。
