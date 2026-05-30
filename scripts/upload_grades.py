"""
学习通成绩回填脚本
将成绩数据回填到学习通批改页面

用法:
    python3 upload_grades.py --class "21计算机网络班" --grades grades.json

grades.json 格式:
{
    "作业关键词1": {"学生名1": 分数, "学生名2": 分数, ...},
    "作业关键词2": {...}
}
"""
import os
import sys
import json
import time
import argparse
from playwright.sync_api import sync_playwright


def get_grade_key(title, assignment_map):
    for keyword, key in assignment_map.items():
        if keyword in title:
            return key
    return None


def collect_class_assignments(frame, class_name, assignment_map, max_pages=5):
    """从作业列表页收集指定班级的作业链接"""
    assignments = {}
    for page_num in range(1, max_pages + 1):
        time.sleep(3)
        page_data = frame.evaluate('''() => {
            const results = [];
            const items = document.querySelectorAll('li');
            for (const item of items) {
                const text = item.innerText || '';
                const links = item.querySelectorAll('a[href*="work/mark"]');
                for (const a of links) {
                    results.push({
                        title: text.split('\\n')[0].trim(),
                        text: text.replace(/\\n/g, ' ').substring(0, 200),
                        href: a.href
                    });
                }
            }
            return results;
        }''')
        for item in page_data:
            if class_name not in item['text']:
                continue
            key = get_grade_key(item['title'], assignment_map)
            if key and key not in assignments:
                assignments[key] = item['href']
                print(f'  ✅ [{key}] {item["title"]}')
        if page_num < max_pages:
            try:
                frame.evaluate(f'''() => {{
                    const lis = document.querySelectorAll('#page ul li');
                    for (const li of lis) {{
                        if (li.innerText.trim() === '{page_num + 1}') {{ li.click(); return true; }}
                    }}
                    return false;
                }}''')
            except:
                break
    return assignments


def fill_grades_for_assignment(page, mark_url, grade_key, grades):
    """在批阅页面填写成绩"""
    print(f'\n📊 处理: {grade_key}')
    page.goto(mark_url, wait_until='domcontentloaded')
    time.sleep(5)

    mark_frame = page.main_frame
    for f in page.frames:
        if 'work' in f.url.lower() and f.url != 'about:blank':
            mark_frame = f
            break

    # 获取学生和输入框映射
    rows_info = mark_frame.evaluate('''() => {
        const inputs = document.querySelectorAll('.scoreInput');
        const results = [];
        inputs.forEach((input, idx) => {
            let el = input;
            let name = '';
            for (let i = 0; i < 15; i++) {
                el = el.parentElement;
                if (!el) break;
                const text = (el.innerText || '').trim();
                const match = text.match(/^([\u4e00-\u9fa5]{2,4})/);
                if (match) { name = match[1]; break; }
            }
            if (name) results.push({name, index: idx});
        });
        return results;
    }''')

    print(f'  找到 {len(rows_info)} 个学生')

    filled = 0
    for info in rows_info:
        name = info['name']
        idx = info['index']
        if name not in grades:
            if name:
                print(f'  ⚠️ {name}: 无评分数据')
            continue
        score = grades[name]
        result = mark_frame.evaluate('''(args) => {
            const inputs = document.querySelectorAll('.scoreInput');
            const input = inputs[args.idx];
            if (!input) return {success: false};
            const nativeSetter = Object.getOwnPropertyDescriptor(
                window.HTMLInputElement.prototype, 'value'
            ).set;
            nativeSetter.call(input, String(args.score));
            input.dispatchEvent(new Event('input', {bubbles: true}));
            input.dispatchEvent(new Event('change', {bubbles: true}));
            input.dispatchEvent(new Event('blur', {bubbles: true}));
            return {success: true, value: input.value};
        }''', {'idx': idx, 'score': score})
        if result.get('success'):
            filled += 1
            print(f'  ✅ {name}: {score}分')
        else:
            print(f'  ❌ {name}: 输入失败')

    page.screenshot(path=f'/tmp/filled_{grade_key}.png')
    print(f'  已填写 {filled} 个成绩')
    return filled


def main():
    parser = argparse.ArgumentParser(description='学习通成绩回填')
    parser.add_argument('--class', dest='class_name', required=True, help='班级名称（如"21计算机网络班"）')
    parser.add_argument('--grades', required=True, help='成绩JSON文件路径')
    parser.add_argument('--course-id', required=True, help='课程ID')
    parser.add_argument('--clazz-id', required=True, help='班级ID')
    parser.add_argument('--cpi', required=True, help='班级CPI')
    parser.add_argument('--cookie', default='/tmp/xuexitong_context.json', help='Cookie文件路径')
    args = parser.parse_args()

    # 读取成绩数据
    with open(args.grades, 'r') as f:
        grades_data = json.load(f)

    # 作业关键词映射
    assignment_map = grades_data.get('_assignment_map', {})
    grades = {k: v for k, v in grades_data.items() if k != '_assignment_map'}

    work_list_url = f'https://mooc2-ans.xuexitong.com/mooc2-ans/work/list?courseid={args.course_id}&clazzid={args.clazz_id}&courseId={args.course_id}&clazzId={args.clazz_id}&cpi={args.cpi}'

    pw = sync_playwright().start()
    browser = pw.chromium.launch(
        headless=False,
        executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
    )
    context = browser.new_context(storage_state=args.cookie, viewport={'width': 1280, 'height': 900})
    page = context.new_page()

    print(f'📚 进入作业列表（{args.class_name}）...')
    page.goto(work_list_url, wait_until='domcontentloaded')
    time.sleep(8)

    frame = page.main_frame
    for f in page.frames:
        if '/work/list' in f.url:
            frame = f
            break

    print(f'\n🔍 收集{args.class_name}的作业链接...')
    assignments = collect_class_assignments(frame, args.class_name, assignment_map)
    print(f'\n📋 共找到 {len(assignments)} 个作业')

    total = 0
    for key, href in assignments.items():
        if key in grades:
            count = fill_grades_for_assignment(page, href, key, grades[key])
            total += count
        time.sleep(2)

    print(f'\n✅ 完成！共填写 {total} 个成绩')
    context.storage_state(path=args.cookie)
    browser.close()
    pw.stop()


if __name__ == '__main__':
    main()
