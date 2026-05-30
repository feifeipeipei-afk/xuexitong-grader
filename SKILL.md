---
name: xuexitong-grader
description: |
  学习通作业自动改卷与成绩登记工具。自动下载学习通学生作业，按学生姓名整理文件，AI视觉分析代码截图评分，生成Excel成绩表，并将成绩回填到学习通批改页面。
  触发场景：
  - 用户要求批改学习通/超星作业
  - 用户要求从学习通下载学生作业
  - 用户要求对代码截图进行AI评分
  - 用户要求生成学生成绩表Excel
  - 用户要求将成绩录入学习通
  - 用户提到"学习通改卷"、"作业批改"、"成绩登记"、"自动评分"
---

# 学习通作业自动改卷

## 完整工作流

### 阶段1: 环境准备

安装依赖:
```bash
pip3 install playwright python-docx Pillow openpyxl
python3 -m playwright install chromium
```

### 阶段2: 登录学习通

用Playwright打开学习通登录页，教师手动登录，保存cookie:
```python
# 登录URL
LOGIN_URL = 'https://passport2.xuexitong.com/login?fid=&newversion=true&refer=https%3A%2F%2Fi.xuexitong.com'
# 登录后保存cookie
context.storage_state(path='/tmp/xuexitong_context.json')
```

### 阶段3: 下载作业

进入课程作业列表页，用教师身份批量下载学生作业zip:
```python
# 作业列表URL格式
WORK_LIST_URL = f'https://mooc2-ans.xuexitong.com/mooc2-ans/work/list?courseid={COURSE_ID}&clazzid={CLAZZ_ID}&courseId={COURSE_ID}&clazzId={CLAZZ_ID}&cpi={CPI}'
```

**关键参数**:
- `courseId`: 课程ID
- `clazzId`: 班级ID（注意区分班级！）
- `cpi`: 班级标识

**注意**: 随堂测验不下载，只处理实验报告和课程作业。

### 阶段4: 文件整理与解析

1. 解压所有zip到临时目录
2. 按学生姓名创建文件夹，将对应作业文件移入
3. 用python-docx解析.docx文件，提取文字和代码截图
4. 生成每个学生的 `_images/` 目录存放代码截图

```python
from docx import Document
doc = Document(docx_path)
# 提取文字
for para in doc.paragraphs:
    text = para.text
# 提取图片
for rel in doc.part.rels.values():
    if "image" in rel.reltype:
        img_data = rel.target_part.blob
```

### 阶段5: AI视觉评分

将每个作业的所有学生代码截图拼成网格图，用AI视觉分析评分:

```python
from PIL import Image
# 拼网格图：每个学生一行，代码截图按列排列
grid_img = Image.new('RGB', (cols * IMG_WIDTH, rows * IMG_HEIGHT), 'white')
```

**评分标准**:
- 代码正确性 40%
- 逻辑合理性 30%
- 代码风格 15%
- 完整性 15%
- 未提交 0分

### 阶段6: 生成Excel

用openpyxl生成成绩表，包含:
- 序号、学号、姓名
- 每次作业的成绩
- 平时成绩（平均分）
- 等级评定

```python
from openpyxl import Workbook
wb = Workbook()
ws = wb.active
# 表头：序号 | 学号 | 姓名 | 实验1 | ... | 实验N | 作业1 | ... | 作业N | 平时成绩 | 等级
```

### 阶段7: 成绩回填学习通

**关键**: 必须选对班级（通过clazzId筛选包含班级名称的作业链接）

```python
# 筛选当前班级的作业
if '目标班级名' in text:
    # 收集该班级的作业链接
```

**成绩输入方式**: 使用Playwright的`fill()`方法或`nativeInputValueSetter`:
```python
# 方法1: Playwright fill
input_el.click(click_count=3)  # 三击全选
input_el.fill(str(score))
input_el.press('Tab')

# 方法2: nativeInputValueSetter (适用于React/Vue框架)
mark_frame.evaluate('''(args) => {
    const input = document.querySelectorAll('.scoreInput')[args.idx];
    const nativeSetter = Object.getOwnPropertyDescriptor(
        window.HTMLInputElement.prototype, 'value'
    ).set;
    nativeSetter.call(input, String(args.score));
    input.dispatchEvent(new Event('input', {bubbles: true}));
    input.dispatchEvent(new Event('change', {bubbles: true}));
    input.dispatchEvent(new Event('blur', {bubbles: true}));
}''', {'idx': idx, 'score': score})
```

**学习通自动保存**: 输入成绩后系统自动保存，无需点击保存按钮。

### 阶段8: 核对

对比Excel中的成绩与录入学习通的成绩，确保一致。

## 项目文件结构

```
xuexitong-auto-grader/
├── config.py              # 配置（路径等）
├── downloader.py          # 学习通作业下载
├── parser.py              # Word文件解析
├── grader.py              # AI评分
├── grid_maker.py          # 网格图生成
├── excel_writer.py        # Excel生成
├── grade_uploader.py      # 成绩回填
├── main.py                # 主入口
├── students/              # 学生文件夹
│   ├── <姓名>/
│   │   ├── *.docx         # 作业文件
│   │   └── _images/       # 代码截图
│   └── _grade_results.json
└── output/
    ├── 成绩表.xlsx
    └── grids/             # 网格图
```

## 重要注意事项

1. **班级选择**: 作业列表包含多个班级的作业，必须严格按`clazzId`筛选目标班级
2. **随堂测验**: 跳过不处理（通常是0待批状态）
3. **成绩保存**: 学习通输入成绩后自动保存，无需额外操作
4. **输入方式**: 优先用`nativeInputValueSetter`，兼容前端框架
5. **作业匹配**: 注意作业名称可能包含"复习"、"阶段测试"等变体
