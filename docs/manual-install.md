# Manual Install

当你的 IDE 暂时不能一步完成“自然语言安装”时，再使用这份手动安装说明。

## 1. 克隆仓库

```bash
git clone https://github.com/zach22-1999/generic-skills.git
cd generic-skills
```

## 2. 找到目标 skill

当前示例：

- `skills/zach-leadership-coach`
- `skills/zach-md-html`

## 3. 放到你的工作区

### Claude Code / Claude App

把目标 skill 目录复制到你的工作区：

```bash
mkdir -p /path/to/your-workspace/.claude/skills
cp -R skills/zach-leadership-coach /path/to/your-workspace/.claude/skills/
# 或者：
cp -R skills/zach-md-html /path/to/your-workspace/.claude/skills/
```

### Codex / Cursor

优先还是让 AI 读取仓库中的 skill 并帮你完成安装。  
如果你必须手动处理，请把目标 skill 目录复制到你自己的工作区技能目录，或按你当前 IDE 的本地 skill/import 机制指向该目录。

## 4. 验证

安装完成后，对 AI 说：

```text
请使用 zach-leadership-coach，帮我做一次领导力原则自检。
```

或：

```text
请使用 zach-md-html，把 examples/input/md-vs-html.md 转成 article 风格 HTML。
```
