import docx


class QuestionExporter:
    def __init__(self, questions):
        self.questions = questions

    def export_to_markdown(self, output_file):
        """导出题目到 Markdown 文件"""
        with open(output_file, "w", encoding="utf-8") as f:
            f.write("# 自动生成的测试题\n\n")

            for q_type, q_list in self.questions.items():
                if q_list:
                    f.write(f"## {q_type}\n\n")
                    for i, question in enumerate(q_list, 1):
                        f.write(f"### {i}. {question['question']}\n\n")

                        if q_type == "选择题":
                            for j, option in enumerate(question['options'], 65):
                                f.write(f"{chr(j)}. {option}\n")
                            f.write(f"\n**答案：{question['answer']}**\n\n")

                        elif q_type == "行顺序题":
                            for j, item in enumerate(question['items'], 1):
                                f.write(f"{j}. {item}\n")
                            f.write(f"\n**正确顺序：{question['answer']}**\n\n")

                        elif q_type == "元素对应关系题":
                            f.write("| 左侧 | 右侧 |\n|------|------|\n")
                            for left, right in zip(question['left'], question['right']):
                                f.write(f"| {left} | {right} |\n")
                            f.write(f"\n**答案：{question['answer']}**\n\n")

                        elif q_type == "简答题":
                            f.write(f"**参考答案：{question['answer']}**\n\n")

            f.write("---\n*本测试题由文档自动生成*")

    def export_to_word(self, output_file):
        """导出题目到 Word 文件"""
        doc = docx.Document()
        doc.add_heading("自动生成的测试题", level=1)

        for q_type, q_list in self.questions.items():
            if q_list:
                doc.add_heading(q_type, level=2)
                for i, question in enumerate(q_list, 1):
                    doc.add_paragraph(f"{i}. {question['question']}")

                    if q_type == "选择题":
                        for j, option in enumerate(question['options'], 65):
                            doc.add_paragraph(f"{chr(j)}. {option}")
                        doc.add_paragraph(f"答案：{question['answer']}", style="Intense Quote")

                    elif q_type == "行顺序题":
                        for j, item in enumerate(question['items'], 1):
                            doc.add_paragraph(f"{j}. {item}")
                        doc.add_paragraph(f"正确顺序：{question['answer']}", style="Intense Quote")

                    elif q_type == "元素对应关系题":
                        table = doc.add_table(rows=1, cols=2)
                        hdr_cells = table.rows[0].cells
                        hdr_cells[0].text = "左侧"
                        hdr_cells[1].text = "右侧"
                        for left, right in zip(question['left'], question['right']):
                            row_cells = table.add_row().cells
                            row_cells[0].text = left
                            row_cells[1].text = right
                        doc.add_paragraph(f"答案：{question['answer']}", style="Intense Quote")

                    elif q_type == "简答题":
                        doc.add_paragraph(f"参考答案：{question['answer']}", style="Intense Quote")

                    doc.add_paragraph()

        doc.save(output_file)