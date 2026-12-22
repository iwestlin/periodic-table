# 言灵周期表 · 龙族

以元素周期表为骨架整理的《龙族》言灵设定可视化网页，单文件 HTML，无外部依赖。

> 本项目由 AI 模型 **deepseek-v4.1-flash**（opencode）制作。

## 在线演示

- [言灵周期表](https://iwestlin.github.io/periodic-table/言灵周期表.html)
- [元素周期表](https://iwestlin.github.io/periodic-table/periodic-table.svg)

![](./言灵周期表.png)

## 页面功能

- **周期表视图**：按照序列号与元素原子序数的对应关系排布言灵，第 8 行为 119–121 延伸位（119 `Uue` Ununennium、120 `Ubn` Unbinilium、121「神谕」）。
- **按血系视图**：切换后，7 种血系源流各占一列，同血系言灵按序列号升序排列。
- **颜色分类**：黑王、白王、青铜与火之王、天空与风之王、海洋与水之王、大地与山之王、未知/其他。
- **搜索与筛选**：支持按言灵名、使用者、命名者、描述搜索，也可点击血系图例筛选。
- **详情弹窗**：展示介绍、发现及命名者、使用者、相关事件、原文引语、对应元素位置等信息。
- **特殊条目**：血源刻印「所罗门的小钥匙」与 7 条路明非作弊码单独收录。

## 文件说明

| 文件 | 说明 |
| --- | --- |
| `言灵周期表.html` | 生成的最终页面（可直接在浏览器打开） |
| `build_wordspirit.py` | 读取 txt 数据并生成言灵周期表的脚本 |
| `generate.py` / `periodic-table.svg` | 元素周期表 SVG 及其生成脚本 |

## 重新生成

```bash
python3 build_wordspirit.py
# 输出：言灵周期表.html
```

## License

MIT
