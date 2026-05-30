"""
Word文件解析器
从.docx文件中提取文字和代码截图

用法:
    python3 docx_parser.py --input file.docx --output-dir ./output
"""
import os
import sys
import argparse
from docx import Document


def parse_docx(docx_path, output_dir):
    """解析docx文件，提取文字和图片"""
    doc = Document(docx_path)
    os.makedirs(output_dir, exist_ok=True)

    # 提取文字
    text_content = []
    for para in doc.paragraphs:
        if para.text.strip():
            text_content.append(para.text)

    # 保存文字
    text_path = os.path.join(output_dir, 'content.txt')
    with open(text_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(text_content))

    # 提取图片
    img_count = 0
    for rel in doc.part.rels.values():
        if "image" in rel.reltype:
            img_data = rel.target_part.blob
            ext = rel.target_ref.split('.')[-1].lower()
            if ext in ('png', 'jpg', 'jpeg', 'gif', 'bmp'):
                img_path = os.path.join(output_dir, f'image_{img_count:03d}.{ext}')
                with open(img_path, 'wb') as f:
                    f.write(img_data)
                img_count += 1

    return len(text_content), img_count


def main():
    parser = argparse.ArgumentParser(description='解析Word文件')
    parser.add_argument('--input', required=True, help='docx文件路径')
    parser.add_argument('--output-dir', required=True, help='输出目录')
    args = parser.parse_args()

    text_count, img_count = parse_docx(args.input, args.output_dir)
    print(f'✅ 解析完成: {text_count}段文字, {img_count}张图片')


if __name__ == '__main__':
    main()
