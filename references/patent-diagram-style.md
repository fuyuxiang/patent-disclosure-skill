# 专利附图规范

## 样式要求

专利附图必须符合中国国家知识产权局的形式要求。

### 基本规则
- 纯黑白线条，禁止使用彩色、灰度填充、阴影、渐变
- 线宽：主线条 1.5pt，辅助线条 1pt，引线 0.5pt
- 无圆角装饰（所有矩形直角）
- 背景纯白（#ffffff），所有线条纯黑（#000000）
- 字体：宋体或黑体，标注文字 12pt，图内文字 10pt

### 附图标记规则
- 使用三位阿拉伯数字编号（101、102、103...）
- 同一部件在所有附图中使用相同标记
- 标记通过引线（细实线+箭头或圆点）连接到对应部件
- 引线不交叉，不穿过其他部件
- 文字标注中首次出现时格式："处理模块（101）"

### 图表类型规范

#### 系统架构图
- 模块用直角矩形表示
- 模块间连接用实线箭头
- 数据流方向用箭头方向表示
- 层次结构用虚线框分组

#### 方法流程图
- 开始/结束：圆角矩形（仅此处可用圆角）
- 处理步骤：矩形
- 判断：菱形
- 步骤间用实线箭头连接
- 步骤标记：S101、S102...或直接用数字标记

#### 数据流图
- 数据源/目的：矩形
- 数据处理：矩形
- 数据存储：开口矩形（左右无边）
- 数据流：带箭头实线

## SVG 生成参数

```python
PATENT_STYLE = {
    "background": "#ffffff",
    "stroke_color": "#000000",
    "stroke_width": 1.5,
    "stroke_width_thin": 1.0,
    "leader_width": 0.5,
    "font_family": "SimSun, 'Songti SC', serif",
    "font_size_label": 12,
    "font_size_inner": 10,
    "node_radius": 0,  # no rounded corners
    "shadow": False,
    "fill": "none",
    "viewbox_width": 960,
    "viewbox_height": 640,
    "export_width": 1200,  # PNG export width
    "export_dpi": 300,
}
```

## 输出规格
- SVG 源文件（矢量，可编辑）
- PNG 导出：宽度 1200px，300dpi
- 命名：`figure-{N}-{描述}.svg` / `.png`
