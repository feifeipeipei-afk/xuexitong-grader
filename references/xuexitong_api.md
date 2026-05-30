# 学习通改卷参数参考

## URL格式

### 作业列表
```
https://mooc2-ans.xuexitong.com/mooc2-ans/work/list?courseid={courseId}&clazzid={clazzId}&courseId={courseId}&clazzId={clazzId}&cpi={cpi}
```

### 批阅页面
```
https://mooc2-ans.xuexitong.com/mooc2-ans/work/mark?courseid={courseId}&clazzid={clazzId}&id={workId}&cpi={cpi}
```

## 页面结构

### 作业列表页
- `li` 元素包含每个作业的信息
- `a[href*="work/mark"]` 是批阅链接
- 班级名称在 `li.innerText` 中

### 批阅页面
- `.scoreInput` - 成绩输入框（每个学生一个）
- 每个输入框向上遍历可找到学生姓名（2-4个中文字符）
- 学生行包含：姓名、学号、提交时间、状态、成绩输入框

## 成绩输入方式

### 推荐: nativeInputValueSetter
```javascript
const input = document.querySelectorAll('.scoreInput')[index];
const nativeSetter = Object.getOwnPropertyDescriptor(
    window.HTMLInputElement.prototype, 'value'
).set;
nativeSetter.call(input, String(score));
input.dispatchEvent(new Event('input', {bubbles: true}));
input.dispatchEvent(new Event('change', {bubbles: true}));
input.dispatchEvent(new Event('blur', {bubbles: true}));
```

### 备选: Playwright fill
```python
input_el = frame.query_selector_all('.scoreInput')[index]
input_el.click(click_count=3)
input_el.fill(str(score))
input_el.press('Tab')
```

## 注意事项

1. 学习通输入成绩后自动保存，无需点击保存按钮
2. 必须按班级名称筛选作业，避免选错班级
3. 随堂测验通常不需要批改（0待批状态）
4. 成绩不能大于100
