# Actions Map · GitHub Actions 依赖清单

一个仓库里，哪些作业还在用旧版 Action？升级共享工作流会影响哪几处？用一个命令列出工作流、作业、步骤与引用版本，追踪本地组合 Action 和可复用工作流。

Offline GitHub Actions dependency inventory and Codex Skill. No GitHub token required.

## 运行

使用 Python 3.10 或更新版本。在本目录中运行以下命令。

```sh
python -m pip install -r requirements.txt
python actions_map.py /path/to/your/repository
python -B -m unittest -v
```

把仓库复制到个人技能目录下的 actions-map 文件夹后，可直接向 Codex 提问「用 $actions-map 列出仓库中引用版本不一致的工作流，标出具体步骤并给出最小升级计划」。

## 示例

在目标仓库 .github/workflows/ci.yml 中保存以下演示内容即可复现版本差异。

```yaml
on: workflow_dispatch
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
  docs:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v5
```

报告中的 mixed_refs 会包含 `{"actions/checkout": ["v4", "v5"]}`。通过 uses 中的 at 字段可定位 build 和 docs 各自的第一步。版本不同可能是有意安排，工具不会自动替换。

## 退出码与边界

- 0 表示完成且没有发现混用引用。1 表示存在引用差异。2 表示检查不完整，例如文件缺失或 YAML 无效。
- 只读取工作区中的声明，不运行工作流或访问远端。单个 YAML 文件限制 1 MiB。不会展开表达式、远端工作流或 YAML 合并键，也不比较不同标签背后的实际提交。
- [GitHub 工作流语法](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) · [组合 Action 元数据](https://docs.github.com/en/actions/reference/workflows-and-actions/metadata-syntax)
