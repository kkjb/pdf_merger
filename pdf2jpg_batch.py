
# -*- coding: utf-8 -*-
"""
===============================================================================
程序名称：PDF批量转JPG
功能说明：
    1. 支持拖放PDF文件、多个PDF文件及文件夹执行。
    2. 支持递归扫描文件夹内的PDF文件。
    3. 使用PyMuPDF将PDF逐页转换为JPG图片。
    4. 图片分辨率300 DPI，保持PDF页面原始物理尺寸。
    5. 按PDF文件名和页码生成图片。
    6. 自动在输入文件或文件夹所在目录创建jpg导出文件夹。
    7. 支持异常记录，单个文件失败不影响其他文件。

运行环境：Python 3.8+
依赖库：PyMuPDF 1.24.11
版本：1.0.0
修改记录：
    V1.0.0  初始版本
===============================================================================
"""

import os
import sys
import pymupdf


DPI = 300
JPG_QUALITY = 95
OUTPUT_FOLDER = "jpg导出"


def convert_pdf(pdf_path, output_dir):
    """将PDF全部页面转换为JPG"""

    try:
        doc = pymupdf.open(pdf_path)

        if doc.is_encrypted and not doc.authenticate(""):
            print(f"[跳过] PDF需要密码：{pdf_path}")
            doc.close()
            return False

        if doc.page_count == 0:
            print(f"[跳过] PDF没有页面：{pdf_path}")
            doc.close()
            return False

        os.makedirs(output_dir, exist_ok=True)

        scale = DPI / 72.0
        matrix = pymupdf.Matrix(scale, scale)

        filename = os.path.splitext(os.path.basename(pdf_path))[0]

        print(f"\n正在处理：{pdf_path}")
        print(f"页面数量：{doc.page_count}")

        for page_num in range(doc.page_count):
            page = doc.load_page(page_num)

            pix = page.get_pixmap(
                matrix=matrix,
                colorspace=pymupdf.csRGB,
                alpha=False
            )

            # 设置JPG图片的DPI元数据
            pix.set_dpi(DPI, DPI)

            output_name = f"{filename}_{page_num + 1}.jpg"
            output_path = os.path.join(output_dir, output_name)

            pix.save(
                output_path,
                output="jpg",
                jpg_quality=JPG_QUALITY
            )

            print(
                f"  [{page_num + 1}/{doc.page_count}] "
                f"{output_name}  "
                f"{pix.width} × {pix.height}"
            )

        doc.close()
        print(f"[完成] {pdf_path}")
        return True

    except Exception as e:
        print(f"[失败] {pdf_path}")
        print(f"原因：{e}")
        return False


def collect_pdfs(input_paths):
    """收集PDF文件及其对应的输出目录"""

    tasks = []
    seen = set()

    for path in input_paths:

        path = os.path.normpath(
            os.path.abspath(path.strip().strip('"').strip("'"))
        )

        if os.path.isfile(path):

            if path.lower().endswith(".pdf"):
                output_dir = os.path.join(
                    os.path.dirname(path),
                    OUTPUT_FOLDER
                )

                key = os.path.normcase(path)

                if key not in seen:
                    tasks.append((path, output_dir))
                    seen.add(key)

            else:
                print(f"[跳过] 不支持的文件：{path}")

        elif os.path.isdir(path):

            output_root = os.path.join(path, OUTPUT_FOLDER)

            for root, dirs, files in os.walk(path):

                # 避免重复扫描输出目录
                dirs[:] = [
                    d for d in dirs
                    if os.path.normcase(
                        os.path.abspath(os.path.join(root, d))
                    ) != os.path.normcase(
                        os.path.abspath(output_root)
                    )
                ]

                for file in files:

                    if not file.lower().endswith(".pdf"):
                        continue

                    pdf_path = os.path.join(root, file)
                    key = os.path.normcase(os.path.abspath(pdf_path))

                    if key in seen:
                        continue

                    # 保留原文件夹层级，避免同名PDF覆盖
                    relative_dir = os.path.relpath(root, path)

                    if relative_dir == ".":
                        output_dir = output_root
                    else:
                        output_dir = os.path.join(
                            output_root,
                            relative_dir
                        )

                    tasks.append((pdf_path, output_dir))
                    seen.add(key)

        else:
            print(f"[无效路径] {path}")

    return tasks


def process_paths(input_paths):
    """批量处理输入路径"""

    tasks = collect_pdfs(input_paths)

    if not tasks:
        print("\n没有找到可处理的PDF文件。")
        return

    print("=" * 65)
    print(f"找到PDF文件：{len(tasks)} 个")
    print(f"输出分辨率：{DPI} DPI")
    print(f"JPG质量：{JPG_QUALITY}")
    print("=" * 65)

    success = 0
    failed = 0

    for pdf_path, output_dir in tasks:

        if convert_pdf(pdf_path, output_dir):
            success += 1
        else:
            failed += 1

    print("\n" + "=" * 65)
    print("批量转换完成")
    print(f"PDF总数：{len(tasks)}")
    print(f"成功：{success}")
    print(f"失败：{failed}")
    print("=" * 65)


if __name__ == "__main__":

    try:
        if len(sys.argv) < 2:
            input_path = input(
                "请拖入PDF文件或文件夹到终端窗口，并回车：\n"
            ).strip()

            input_paths = [input_path] if input_path else []

        else:
            input_paths = sys.argv[1:]

        if not input_paths:
            print("没有输入有效路径。")
        else:
            process_paths(input_paths)

    except Exception as e:
        print(f"\n程序发生异常：{e}")

    finally:
        input("\n按回车退出...")
