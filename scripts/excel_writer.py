"""
Excel成绩表生成器
生成包含学号、姓名、每次作业成绩、平时成绩、等级的Excel

用法:
    python3 excel_writer.py --grades grades.json --output output.xlsx

grades.json 格式:
{
    "学生名1": {"作业1": 分数, "作业2": 分数, ...},
    "学生名2": {...}
}
"""
import os
import sys
import json
import argparse
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side, PatternFill
from openpyxl.utils import get_column_letter


def get_grade_level(score):
    if score >= 90: return '优秀'
    elif score >= 80: return '良好'
    elif score >= 70: return '中等'
    elif score >= 60: return '及格'
    return '不及格'


def generate_excel(students, assignments, grades, output_path):
    """
    students: [(姓名, 学号), ...]
    assignments: [作业名1, 作业名2, ...]
    grades: {姓名: {作业名: 分数, ...}}
    """
    wb = Workbook()
    ws = wb.active
    ws.title = '成绩表'

    # 样式
    title_font = Font(bold=True, size=14)
    header_font = Font(bold=True, size=10, color='FFFFFF')
    header_fill = PatternFill(start_color='2F5496', end_color='2F5496', fill_type='solid')
    avg_fill = PatternFill(start_color='E2EFDA', end_color='E2EFDA', fill_type='solid')
    cell_align = Alignment(horizontal='center', vertical='center', wrap_text=True)
    border = Border(
        left=Side(style='thin'), right=Side(style='thin'),
        top=Side(style='thin'), bottom=Side(style='thin')
    )

    # 标题
    ws.merge_cells(f'A1:{get_column_letter(3 + len(assignments) + 2)}1')
    ws.cell(row=1, column=1, value='学生成绩表').font = title_font
    ws.cell(row=1, column=1).alignment = Alignment(horizontal='center')

    # 表头
    headers = ['序号', '学号', '姓名'] + assignments + ['平时成绩', '等级']
    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=2, column=col, value=h)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = cell_align
        cell.border = border

    # 数据
    for row_idx, (name, sid) in enumerate(students, 3):
        ws.cell(row=row_idx, column=1, value=row_idx - 2).alignment = cell_align
        ws.cell(row=row_idx, column=1).border = border
        ws.cell(row=row_idx, column=2, value=sid).alignment = cell_align
        ws.cell(row=row_idx, column=2).border = border
        ws.cell(row=row_idx, column=3, value=name).alignment = cell_align
        ws.cell(row=row_idx, column=3).border = border

        scores = []
        for i, a in enumerate(assignments):
            score = grades.get(name, {}).get(a, 0)
            scores.append(score)
            cell = ws.cell(row=row_idx, column=4 + i, value=score)
            cell.alignment = cell_align
            cell.border = border
            if score >= 90:
                cell.font = Font(color='006100')
            elif score < 60:
                cell.font = Font(color='9C0006', bold=True)

        avg = round(sum(scores) / len(scores), 1) if scores else 0
        level = get_grade_level(avg)

        cell = ws.cell(row=row_idx, column=4 + len(assignments), value=avg)
        cell.alignment = cell_align
        cell.border = border
        cell.font = Font(bold=True, size=11)
        cell.fill = avg_fill

        cell = ws.cell(row=row_idx, column=5 + len(assignments), value=level)
        cell.alignment = cell_align
        cell.border = border
        cell.font = Font(bold=True)

    # 列宽
    ws.column_dimensions['A'].width = 6
    ws.column_dimensions['B'].width = 22
    ws.column_dimensions['C'].width = 10
    for i in range(len(assignments)):
        ws.column_dimensions[get_column_letter(4 + i)].width = 14
    ws.column_dimensions[get_column_letter(4 + len(assignments))].width = 10
    ws.column_dimensions[get_column_letter(5 + len(assignments))].width = 8

    ws.freeze_panes = 'D3'

    wb.save(output_path)
    print(f'✅ 成绩表已生成: {output_path}')


def main():
    parser = argparse.ArgumentParser(description='生成Excel成绩表')
    parser.add_argument('--grades', required=True, help='成绩JSON文件')
    parser.add_argument('--output', required=True, help='输出Excel路径')
    args = parser.parse_args()

    with open(args.grades, 'r') as f:
        data = json.load(f)

    students = data.get('students', [])
    assignments = data.get('assignments', [])
    grades = data.get('grades', {})

    generate_excel(students, assignments, grades, args.output)


if __name__ == '__main__':
    main()
