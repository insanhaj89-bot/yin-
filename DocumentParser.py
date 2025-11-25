import docx
import pdfplumber
import pytesseract
from pdf2image import convert_from_path
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os
import io
from PIL import Image
from typing import Dict, List, Any, Optional, Tuple


class DocumentParser:
    """
    一个健壮的文档解析器，支持docx和pdf格式。
    能够提取文本、表格和图片，并尝试对图片中的文字进行OCR识别。
    """

    # 定义常量，避免魔法字符串
    SUPPORTED_FORMATS = {'.docx', '.pdf'}
    TEXT_KEY = 'text'
    TABLES_KEY = 'tables'
    IMAGES_KEY = 'images'

    def __init__(self, tesseract_cmd_path: Optional[str] = None):
        """
        初始化解析器。

        :param tesseract_cmd_path: Tesseract-OCR可执行文件的路径。
                                   如果已添加到系统PATH，则无需指定。
        """
        if tesseract_cmd_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd_path

        # 检查关键依赖
        self._check_dependencies()

    def _check_dependencies(self):
        """检查必要的系统依赖是否可用。"""
        try:
            # 检查Tesseract
            pytesseract.get_tesseract_version()
        except pytesseract.TesseractNotFoundError:
            raise RuntimeError(
                "未找到Tesseract OCR引擎。请先安装它，并确保它在系统PATH中， "
                "或在初始化DocumentParser时通过tesseract_cmd_path参数指定其路径。"
            )

    def parse_docx(self, file_path: str, output_dir: str = ".") -> Dict[str, Any]:
        """
        解析docx文件，提取文本、表格和图片。

        :param file_path: docx文件路径。
        :param output_dir: 提取的图片保存目录。
        :return: 包含文本、表格和图片路径的字典。
        """
        if not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)

        content = {self.TEXT_KEY: [], self.TABLES_KEY: [], self.IMAGES_KEY: []}
        doc = docx.Document(file_path)

        # 提取文本
        for para in doc.paragraphs:
            para_text = para.text.strip()
            if para_text:
                content[self.TEXT_KEY].append(para_text)

        # 提取表格
        for table in doc.tables:
            table_data = []
            for row in table.rows:
                row_data = [cell.text.strip() for cell in row.cells]
                table_data.append(row_data)
            content[self.TABLES_KEY].append(table_data)

        # 提取图片 (真正地提取并保存)
        img_id = 0
        for rel in doc.part.related_parts.values():
            if "image" in rel.content_type:
                img_data = rel.blob
                img_filename = f"docx_image_{img_id}.{rel.content_type.split('/')[-1]}"
                img_save_path = os.path.join(output_dir, img_filename)

                with open(img_save_path, "wb") as f:
                    f.write(img_data)

                content[self.IMAGES_KEY].append(img_save_path)

                # 对提取的图片进行OCR
                try:
                    img = Image.open(io.BytesIO(img_data))
                    ocr_text = pytesseract.image_to_string(img).strip()
                    if ocr_text:
                        content[self.TEXT_KEY].append(f"[图片{img_id}内容] {ocr_text}")
                except Exception as e:
                    print(f"警告: 对图片 {img_filename} 进行OCR时出错: {e}")

                img_id += 1

        return content

    def parse_pdf(self, file_path: str, output_dir: str = ".") -> Dict[str, Any]:
        """
        解析pdf文件，提取文本、表格和图片。
        优化了性能，只打开一次PDF文件。

        :param file_path: pdf文件路径。
        :param output_dir: 提取的图片保存目录。
        :return: 包含文本、表格和图片路径的字典。
        """
        if not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)

        content = {self.TEXT_KEY: [], self.TABLES_KEY: [], self.IMAGES_KEY: []}

        with pdfplumber.open(file_path) as pdf:
            # 第一遍：提取文本、表格和嵌入式图像
            for page_num, page in enumerate(pdf.pages):
                # 提取文本
                page_text = page.extract_text()
                if page_text:
                    # 将页面文本按行分割，并过滤空行
                    content[self.TEXT_KEY].extend([t.strip() for t in page_text.split('\n') if t.strip()])

                # 提取表格
                tables = page.extract_tables()
                for table in tables:
                    content[self.TABLES_KEY].append(table)

                # 提取页面中的嵌入式图像
                for img_id, img in enumerate(page.images):
                    # img['stream'] 包含了图片的原始二进制数据
                    img_bytes = img['stream'].get_data()
                    # 尝试从图片字典中获取文件名和扩展名
                    img_name = img.get('name', f"pdf_image_{page_num}_{img_id}")
                    img_ext = img.get('ext', 'png')
                    img_filename = f"{img_name}.{img_ext}"
                    img_save_path = os.path.join(output_dir, img_filename)

                    with open(img_save_path, "wb") as f:
                        f.write(img_bytes)

                    content[self.IMAGES_KEY].append(img_save_path)

                    # 对嵌入式图像进行OCR
                    try:
                        img_pil = Image.open(io.BytesIO(img_bytes))
                        ocr_text = pytesseract.image_to_string(img_pil).strip()
                        if ocr_text:
                            content[self.TEXT_KEY].append(f"[页面{page_num + 1}图片{img_id}内容] {ocr_text}")
                    except Exception as e:
                        print(f"警告: 对图片 {img_filename} 进行OCR时出错: {e}")

            # 第二遍：处理扫描版PDF（即页面本身是一张大图）
            # 我们通过判断是否有文本被提取出来，来决定是否需要进行这一步
            # 如果content['text']为空，说明可能是扫描件
            is_scanned_pdf = not any(content[self.TEXT_KEY])
            if is_scanned_pdf:
                print("检测到可能是扫描版PDF，将对每页进行OCR...")
                # 使用convert_from_path将每页转为图片，然后进行OCR
                # 注意：这里会再次打开PDF，但对于扫描件这是必要的
                images = convert_from_path(file_path)
                for page_num, img in enumerate(images):
                    img_filename = f"pdf_scanned_page_{page_num + 1}.png"
                    img_save_path = os.path.join(output_dir, img_filename)
                    img.save(img_save_path)
                    content[self.IMAGES_KEY].append(img_save_path)

                    ocr_text = pytesseract.image_to_string(img).strip()
                    if ocr_text:
                        content[self.TEXT_KEY].append(f"[扫描页面{page_num + 1}内容] {ocr_text}")

        return content

    def parse_document(self, file_path: str, output_dir: str = ".") -> Dict[str, Any]:
        """
        根据文件类型选择合适的解析方法。

        :param file_path: 文档文件路径。
        :param output_dir: 提取的图片保存目录。
        :return: 包含文本、表格和图片路径的字典。
        :raises ValueError: 如果文件格式不支持。
        :raises FileNotFoundError: 如果文件不存在。
        """
        if not os.path.isfile(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")

        file_ext = os.path.splitext(file_path)[1].lower()

        if file_ext not in self.SUPPORTED_FORMATS:
            raise ValueError(f"不支持的文件格式: {file_ext}。支持的格式为: {', '.join(self.SUPPORTED_FORMATS)}")

        try:
            if file_ext == '.docx':
                return self.parse_docx(file_path, output_dir)
            elif file_ext == '.pdf':
                return self.parse_pdf(file_path, output_dir)
            else:
                # 理论上不会走到这里，因为前面已经检查过格式
                raise ValueError(f"未知的错误，无法解析文件: {file_path}")
        except Exception as e:
            raise RuntimeError(f"解析文件 {file_path} 时发生错误: {e}") from e


# --- 使用示例 ---
if __name__ == "__main__":
    # 初始化解析器。如果Tesseract未添加到系统PATH，请指定路径。
    # 在Windows上可能是 r'C:\Program Files\Tesseract-OCR\tesseract.exe'
    # 在macOS上可能是 '/usr/local/bin/tesseract'
    parser = DocumentParser()

    # 选择一个文件进行测试
    test_file = "example.docx"  # 或者 "example.pdf"

    if os.path.exists(test_file):
        try:
            parsed_data = parser.parse_document(test_file, output_dir="extracted_media")

            print("--- 提取的文本 ---")
            print("\n".join(parsed_data['text'][:5]))  # 只打印前5行
            if len(parsed_data['text']) > 5:
                print("...")

            print(f"\n--- 提取的表格数量: {len(parsed_data['tables'])} ---")
            if parsed_data['tables']:
                print("第一个表格预览:")
                for row in parsed_data['tables'][0][:3]:  # 预览前3行
                    print(row)
                if len(parsed_data['tables'][0]) > 3:
                    print("...")

            print(f"\n--- 提取的图片路径 ---")
            for img_path in parsed_data['images']:
                print(img_path)

        except Exception as e:
            print(f"处理文件时出错: {e}")
    else:
        print(f"测试文件 '{test_file}' 不存在，请替换为实际的文件路径。")