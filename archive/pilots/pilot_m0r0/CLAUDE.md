# 工作区说明

目标游戏 ID：game_C
可写目录：scratch/。不得联网。

## 命令速查（事实性描述）

```
python bridge/play.py open game_C --backend local   # 打开环境，新建一个 run
python bridge/play.py state                # 打印当前关卡、动作计数、对象概览
python bridge/play.py act ACTION1          # 执行一个动作（ACTION1..ACTION5），打印变化摘要
python bridge/play.py act click R C        # 点击网格坐标（R=行, C=列，0..63）
python bridge/play.py act ACTION3 --predict F   # 执行动作并与文件 F 中的预测网格比对
python bridge/play.py batch plan.txt       # 按文件逐行执行动作序列
python bridge/play.py batch plan.txt --guard H  # 同上，且每步先用假设 H 预测、失配即停
python bridge/play.py reset                # 重置（重置也计入动作数）
python bridge/play.py log --last N         # 打印最近 N 条历史（每条一行）
python bridge/play.py frame --to FILE      # 把当前原始网格写入 FILE（stdout 只给路径）
python bridge/play.py baseline             # 打印每关的人类基准动作数
python bridge/play.py close                # 收尾并写 summary
python -m arcutil.verify <run_dir> <hyp_dir>    # 对历史回放验证假设文件（.py，需定义 HYPOTHESIS）
```

arcutil/ 是纯函数库：objects（连通域/对象追踪）、diff、search（在假设的
step 函数上做 BFS/A*）、hypothesis（假设接口：id/scope/mask()/step()）。

## 输出格式说明

act 的摘要每行含义：moved/added/removed/recolored 为对象级变化；
no_op 表示网格无变化；hash 为网格指纹；level 为关卡变化；
score_signal 出现 WIN / GAME_OVER 时为终局信号。
