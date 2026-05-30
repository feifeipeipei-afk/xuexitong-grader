"""
网格图生成器
将每个作业的所有学生代码截图拼成一张网格图，用于AI视觉评分

用法:
    python3 grid_maker.py --students-dir ./students --output-dir ./output/grids
"""
import os
import sys
import argparse
from PIL import Image, ImageDraw, ImageFont


IMG_WIDTH = 400
IMG_HEIGHT = 600
PADDING = 5
HEADER_HEIGHT = 30


def make_grid(assignment_name, student_images, output_path):
    """为一个作业生成网格图"""
    if not student_images:
        return

    # 计算网格尺寸
    cols = min(len(student_images), 4)
    rows = (len(student_images) + cols - 1) // cols

    grid_width = cols * (IMG_WIDTH + PADDING) + PADDING
    grid_height = rows * (IMG_HEIGHT + HEADER_HEIGHT + PADDING) + PADDING + 50

    grid_img = Image.new('RGB', (grid_width, grid_height), 'white')
    draw = ImageDraw.Draw(grid_img)

    # 标题
    try:
        font = ImageFont.truetype('/System/Library/Fonts/PingFang.ttc', 20)
        small_font = ImageFont.truetype('/System/Library/Fonts/PingFang.ttc', 14)
    except:
        font = ImageFont.load_default()
        small_font = font

    draw.text((PADDING, PADDING), f'📊 {assignment_name}', fill='black', font=font)

    # 放置每个学生的截图
    for idx, (student_name, img_path) in enumerate(student_images):
        col = idx % cols
        row = idx // cols

        x = PADDING + col * (IMG_WIDTH + PADDING)
        y = 50 + PADDING + row * (IMG_HEIGHT + HEADER_HEIGHT + PADDING)

        # 学生姓名
        draw.text((x, y), student_name, fill='blue', font=small_font)

        # 图片
        try:
            img = Image.open(img_path)
            img = img.resize((IMG_WIDTH, IMG_HEIGHT), Image.LANCZOS)
            grid_img.paste(img, (x, y + HEADER_HEIGHT))
        except Exception as e:
            draw.text((x, y + HEADER_HEIGHT), f'❌ 加载失败: {e}', fill='red', font=small_font)

    grid_img.save(output_path)
    print(f'  ✅ {assignment_name}: {len(student_images)}人 -> {output_path}')


def main():
    parser = argparse.ArgumentParser(description='生成代码截图网格图')
    parser.add_argument('--students-dir', required=True, help='学生文件夹目录')
    parser.add_argument('--output-dir', required=True, help='网格图输出目录')
    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)

    # 收集每个作业的所有学生截图
    assignment_images = {}
    for student_name in sorted(os.listdir(args.students_dir)):
        student_dir = os.path.join(args.students_dir, student_name)
        if not os.path.isdir(student_dir) or student_name.startswith('_'):
            continue
        images_dir = os.path.join(student_dir, '_images')
        if not os.path.isdir(images_dir):
            continue
        for img_file in sorted(os.listdir(images_dir)):
            if not img_file.lower().endswith(('.png', '.jpg', '.jpeg')):
                continue
            # 从文件名推断作业名
            assignment = img_file.rsplit('.', 1)[0]
            if assignment not in assignment_images:
                assignment_images[assignment] = []
            assignment_images[assignment].append((student_name, os.path.join(images_dir, img_file)))

    print(f'📋 找到 {len(assignment_images)} 个作业的截图')
    for assignment, images in assignment_images.items():
        output_path = os.path.join(args.output_dir, f'{assignment}.png')
        make_grid(assignment, images, output_path)

    print(f'\n✅ 网格图已保存到 {args.output_dir}')


if __name__ == '__main__':
    main()
