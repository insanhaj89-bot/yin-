# 这是一个示例 Python 脚本。
from DocumentParser import DocumentParser
from QuestionExporter import QuestionExporter
from QuestionGenerator import QuestionGenerator


# 按 Shift+F10 执行或将其替换为您的代码。
# 按 双击 Shift 在所有地方搜索类、文件、工具窗口、操作和设置。


def print_hi(name):
    # 在下面的代码行中使用断点来调试脚本。
    print(f'Hi, {name}')  # 按 Ctrl+F8 切换断点。


# 按装订区域中的绿色按钮以运行脚本。
if __name__ == '__main__':
    print_hi('PyCharm')

# 访问 https://www.jetbrains.com/help/pycharm/ 获取 PyCharm 帮助

def main():
    # 文档路径
    file_path = "docx"  # 或 "test_document.pdf"

    try:
        # 解析文档
        parser = DocumentParser()
        content = parser.parse_document(file_path)
        print("文档解析完成")

        # 生成题目
        generator = QuestionGenerator(content)
        all_questions = generator.generate_all_questions()
        print("题目生成完成")

        # 导出题目
        exporter = QuestionExporter(all_questions)
        exporter.export_to_markdown("generated_questions.md")
        exporter.export_to_word("generated_questions.docx")
        print("题目已导出到文件")

        # 打印生成的题目数量
        for q_type, q_list in all_questions.items():
            print(f"{q_type}：{len(q_list)} 道")

    except Exception as e:
        print(f"发生错误：{str(e)}")


if __name__ == "__main__":
    main()
