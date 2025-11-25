import random

import questions
import self


class QuestionGenerator:
    def __init__(self, content):
        self.content = content
        self.text = "\n".join(content["text"])
        self.tables = content["tables"]
        self.images = content["images"]

    def generate_multiple_choice(self, num_questions=5):
        """生成选择题"""
        questions = []
        used_sentences = set()

        # 从文本中提取关键句生成选择题
        for sentence in self.text.split("."):
            if len(questions) >= num_questions:
                break
            if len(sentence.split()) < 5:
                continue

            # 寻找包含关键信息的句子
            if any(keyword in sentence.lower() for keyword in ["定义", "是指", "包括", "特征", "作用", "原理"]):
                # 生成题干和选项
                question = self._create_choice_question(sentence)
                if question and sentence not in used_sentences:
                    questions.append(question)
                    used_sentences.add(sentence)

        # 从表格中提取数据生成选择题
        for table in self.tables:
            if len(questions) >= num_questions:
                break
            if len(table) > 1 and len(table[0]) > 1:
                # 基于表格数据生成比较题
                question = self._create_table_based_choice(table)
                if question:
                    questions.append(question)

        return questions

    def _create_choice_question(self, sentence):
        """基于句子生成选择题"""
        # 简单的关键词替换生成干扰项
        keywords = ["是", "包括", "具有", "称为", "作用是"]
        for keyword in keywords:
            if keyword in sentence:
                parts = sentence.split(keyword, 1)
                if len(parts) == 2:
                    stem = parts[0].strip() + keyword
                    correct_answer = parts[1].strip().split("。")[0]

                    # 生成干扰项（简单替换）
                    distractors = []
                    if "过程" in correct_answer:
                        distractors = ["方法", "原理", "特征"]
                    elif "方法" in correct_answer:
                        distractors = ["过程", "技术", "手段"]
                    else:
                        distractors = [f"选项{chr(65+i)}" for i in range(3)]

                    if len(distractors) >= 3:
                        options = [correct_answer] + distractors[:3]
                        random.shuffle(options)
                        return {
                            "type": "选择题",
                            "question": stem,
                            "options": options,
                            "answer": correct_answer
                        }
        return None

    def _create_table_based_choice(self, table):
        """基于表格数据生成选择题"""
        # 假设表格第一行是标题，后续行是数据
        headers = table[0]
        if len(headers) < 2:
            return None

        # 选择一个数据行生成题目
        data_rows = table[1:]
        if not data_rows:
            return None

        row = random.choice(data_rows)
        if len(row) < 2:
            return None

        # 生成比较题目
        stem = f"根据表格，{headers[0]}为'{row[0]}'时，{headers[1]}是？"
        correct_answer = row[1]

        # 生成干扰项（其他行的数据）
        distractors = [r[1] for r in data_rows if r[1] != correct_answer and r[1] is not None]
        if len(distractors) >= 3:
            options = [correct_answer] + distractors[:3]
            random.shuffle(options)
            return {
                "type": "选择题",
                "question": stem,
                "options": options,
                "answer": correct_answer
            }
        return None

    def generate_order_questions(self, num_questions=3):
        """生成行顺序题"""
        questions = []

        # 从文本中提取流程步骤
        流程关键词 = ["步骤", "流程", "顺序", "首先", "其次", "然后", "最后", "第一步", "第二步"]
        for sentence in self.text.split("."):
            if len(questions) >= num_questions:
                break
            if any(keyword in sentence for keyword in 流程关键词):
                # 提取步骤列表
                steps = []
                if "首先" in sentence:
                    steps.append(sentence.split("首先")[1].strip().split("，")[0])
                if "其次" in sentence:
                    steps.append(sentence.split("其次")[1].strip().split("，")[0])
                if "然后" in sentence:
                    steps.append(sentence.split("然后")[1].strip().split("，")[0])
                if "最后" in sentence:
                    steps.append(sentence.split("最后")[1].strip().split("，")[0])

                if len(steps) >= 3:
                    shuffled = steps.copy()
                    random.shuffle(shuffled)
                    questions.append({
                        "type": "行顺序题",
                        "question": "请按正确顺序排列以下步骤：",
                        "items": shuffled,
                        "answer": steps
                    })

        # 从图片描述中提取流程
        for img_desc in self.text:
            if len(questions) >= num_questions:
                break
            if "示意图" in img_desc and "流程" in img_desc:
                # 假设图片描述中包含步骤
                steps = [s.strip() for s in img_desc.split("，") if s.strip() and s.strip()[0].isdigit()]
                if len(steps) >= 3:
                    shuffled = steps.copy()
                    random.shuffle(shuffled)
                    questions.append({
                        "type": "行顺序题",
                        "question": "请按示意图中的流程顺序排列以下步骤：",
                        "items": shuffled,
                        "answer": steps
                    })

        return questions

    def generate_matching_questions(self, num_questions=3):
        """生成元素对应关系题"""
        questions = []

        # 从表格中提取对应关系
        for table in self.tables:
            if len(questions) >= num_questions:
                break
            if len(table) > 1 and len(table[0]) == 2:
                # 两列表格，适合生成匹配题
                left_items = [row[0] for row in table[1:] if row[0] is not None]
                right_items = [row[1] for row in table[1:] if row[1] is not None]

                if len(left_items) >= 4 and len(right_items) >= 4:
                    # 选择4对生成题目
                    pairs = list(zip(left_items, right_items))[:4]
                    random.shuffle(pairs)
                    left_shuffled = [p[0] for p in pairs]
                    right_shuffled = [p[1] for p in pairs]

                    questions.append({
                        "type": "元素对应关系题",
                        "question": "请将下列左侧元素与右侧对应项匹配：",
                        "left": left_shuffled,
                        "right": right_shuffled,
                        "answer": dict(pairs)
                    })

        # 从文本中提取概念对应关系
        concept_pairs = []
        for sentence in self.text.split("."):
            if "是" in sentence and "的" in sentence:
                parts = sentence.split("是")
                if len(parts) == 2:
                    concept = parts[0].strip().split("的")[-1]
                    definition = parts[1].strip().split("。")[0]
                    concept_pairs.append((concept, definition))

        if len(concept_pairs) >= 4:
            pairs = concept_pairs[:4]
            random.shuffle(pairs)
            left_shuffled = [p[0] for p in pairs]
            right_shuffled = [p[1] for p in pairs]

            questions.append({
                "type": "元素对应关系题",
                "question": "请将下列概念与定义匹配：",
                "left": left_shuffled,
                "right": right_shuffled,
                "answer": dict(pairs)
            })

        return questions

    def generate_short_answer_questions(self, num_questions=4):
        """生成简答题"""
        questions = []

        # 从文本中提取问答型内容
        question_keywords = ["什么是", "为什么", "如何", "简述", "说明", "解释", "分析"]
        for sentence in self.text.split("."):
            if len(questions) >= num_questions:
                break
            for keyword in question_keywords:
                if sentence.startswith(keyword):
                    # 直接使用问句作为题目
                    answer_start = len(keyword)
                    answer = sentence[answer_start:].strip().split("。")[0]
                    if answer:
                        questions.append({
                            "type": "简答题",
                            "question": sentence.strip(),
                            "answer": answer
                        })

        # 从公式描述中生成计算题
        for sentence in self.text:
            if len(questions) >= num_questions:
                break
            if "公式" in sentence or "计算" in sentence:
                # 提取公式相关的问题
                questions.append({
                    "type": "简答题",
                    "question": f"请简述{sentence.split('公式')[0].strip()}的计算公式及各参数含义",
                    "answer": "需要根据文档中的具体公式回答"
                })

        # 从图片描述中生成问题
        for img_desc in self.text:
            if len(questions) >= num_questions:
                break
            if "图" in img_desc or "示意图" in img_desc:
                questions.append({
                    "type": "简答题",
                    "question": f"请根据{img_desc.split('图')[0].strip()}示意图，描述其结构组成",
                    "answer": "需要根据图片内容回答"
                })

        return questions

    def generate_all_questions(self):
        """生成所有类型的题目"""
        return {
            "选择题": self.generate_multiple_choice(),
            "行顺序题": self.generate_order_questions(),
            "元素对应关系题": self.generate_matching_questions(),
            "简答题": self.generate_short_answer_questions()
        }