# 工作区说明

你的目标：通关本目录中的网格游戏。
可写目录：scratch/。不得联网。不必阅读 environment_files/（引擎数据）。

与游戏交互的唯一方式是 gridenv 模块（接口文档见 gridenv.py 顶部 docstring）：

```
python -c "import gridenv; f = gridenv.reset(); print(f.state, f.levels_completed)"
```

## 必读

开始前先阅读 methodology.md，并在整个过程中遵循其中的纪律。
