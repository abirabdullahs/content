import html
import json
import re
from pathlib import Path


ROOT = Path(r"F:\tution element\Lectures\hsc-chemistry\hsc-chemistry")
STATE = Path(
    r"C:\Users\Abir Abdullah\.copilot\session-state\fc626cbd-e737-4f05-85d2-54c86a6d1f36\files"
)
CHAPTER = "gunogoto-roshayon"
LECTURE = "lecture-2"
TITLE = "লেকচার ০২ : হাইড্রোজেন পরমাণুর বর্ণালি"
DIGITS = "০১২৩৪৫৬৭৮৯"
LETTERS = "কখগঘ"
MCQ_IMAGE_ROOT = f"assets/images/{CHAPTER}/{LECTURE}"
CQ_IMAGE_ROOT = f"assets/images/{CHAPTER}/{LECTURE}/t-01"
MCQ_Q_RE = re.compile(r"^([০-৯]{2,3})\.\s*(.*)$")
MCQ_ANSWER_RE = re.compile(r"উত্তর\s*[.:ঃ]?\s*([কখগঘ])")
OPTIONS_RE = re.compile(r"\(([কখগঘ])\)")
CQ_Q_RE = re.compile(r"^(\d{2})\.\s*\[([^\]]+)\]")
CQ_PART_RE = re.compile(r"^\(([কখগঘঙচ])\)\s*(.*)$")
IMAGE_BLOCK_RE = re.compile(r"\[IMG ([^\]]+)\]")
TOPICS = {
    "তড়িৎ চৌম্বকীয় বর্ণালি",
    "তড়িৎ চুম্বকীয় বর্ণালি",
    "হাইড্রোজেন বর্ণালি",
    "UV রশ্মির ব্যবহার",
    "IR, MRI রশ্মির ব্যবহার",
}


def number(value):
    return int("".join(str(DIGITS.index(ch)) if ch in DIGITS else ch for ch in value))


def source_lines(path):
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^\d{4}\s?(.*)$", line)
        if match:
            text = match.group(1).strip()
            if text:
                rows.append(text)
    return rows


def image_names(text):
    match = IMAGE_BLOCK_RE.search(text)
    if not match:
        return []
    return [
        item.strip().removeprefix("media/")
        for item in match.group(1).split(",")
        if item.strip()
    ]


def pretty(text):
    value = html.escape(text, quote=False)
    value = value.replace("1λ", "1/λ").replace("hcλ", "hc/λ").replace("cλ", "c/λ")
    value = value.replace("hcΔE", "hc/ΔE").replace("RH", "R<sub>H</sub>")
    for token, rendered in (
        ("nL2", "n<sub>L</sub><sup>2</sup>"),
        ("nH2", "n<sub>H</sub><sup>2</sup>"),
        ("nB2", "n<sub>B</sub><sup>2</sup>"),
        ("nC2", "n<sub>C</sub><sup>2</sup>"),
        ("n12", "n<sub>1</sub><sup>2</sup>"),
        ("n22", "n<sub>2</sub><sup>2</sup>"),
        ("n32", "n<sub>3</sub><sup>2</sup>"),
        ("n42", "n<sub>4</sub><sup>2</sup>"),
        ("n52", "n<sub>5</sub><sup>2</sup>"),
        ("Z2", "Z<sup>2</sup>"),
        ("En", "E<sub>n</sub>"),
        ("E1", "E<sub>1</sub>"),
        ("E2", "E<sub>2</sub>"),
        ("H2", "H<sub>2</sub>"),
        ("O2", "O<sub>2</sub>"),
    ):
        value = value.replace(token, rendered)
    value = re.sub(
        r"(?<!\d)10([−-]\d{1,3})(?=(?:\s*(?:nm|cm|m|Hz|J|Å)|[–—-]|$))",
        r"10<sup>\1</sup>",
        value,
    )
    value = re.sub(
        r"(?<!\d)10(\d{1,3})(?=\s*(?:nm|cm|m|Hz|J|Å)|[–—])",
        r"10<sup>\1</sup>",
        value,
    )
    value = re.sub(r"\b(cm|m|s|Hz)([−-]\d+)\b", r"\1<sup>\2</sup>", value)
    return value.replace("\n", "<br>")


def paragraph(text, image_map=None):
    names = image_names(text)
    if names:
        return "".join(
            '<p><img src="' + html.escape((image_map or {})[name], quote=True)
            + '" alt="প্রশ্নের চিত্র" loading="lazy"></p>'
            for name in names
            if name in (image_map or {})
        )
    value = pretty(text)
    return "<p>" + value + "</p>" if value else ""


def render_stimulus(rows, image_map):
    result = []
    for row in rows:
        names = image_names(row)
        if names:
            for name in names:
                src = image_map.get(name)
                if not src:
                    continue
                result.append(
                    '<p><img src="' + html.escape(src, quote=True)
                    + '" alt="প্রশ্নের চিত্র" loading="lazy"></p>'
                )
        else:
            value = paragraph(row)
            if value:
                result.append(value)
    return "".join(result)


def render_mcq_context(rows, image_map):
    result = []
    for row in rows:
        names = image_names(row)
        if names:
            for name in names:
                src = image_map.get(name)
                if src:
                    result.append(
                        '<img src="' + html.escape(src, quote=True)
                        + '" alt="প্রশ্নের চিত্র" loading="lazy">'
                    )
        else:
            result.append(pretty(row))
    return "<br>".join(value for value in result if value)


mcq_rows = source_lines(STATE / "lecture2-mcq-source.txt")
mcq_images = {
    "2bee9eb69d037c32c3be69dbf34d14656798cb80.jpg":
        f"{MCQ_IMAGE_ROOT}/mcq-217/image-01.jpg",
    "dec2d9cbae73ff2ee999907bc374e8c1d14594b2.jpg":
        f"{MCQ_IMAGE_ROOT}/mcq-219/image-01.jpg",
}
items = []
topic = ""
current = None
context = []
context_range = None


def finish_mcq():
    if current is None:
        return
    content = "\n".join(current["question_lines"])
    option_matches = list(OPTIONS_RE.finditer(content))
    question_end = option_matches[0].start() if option_matches else len(content)
    prompt = content[:question_end]
    reference = re.search(r"\s*\[([^\]]+)\]\s*$", current["first_line"])
    ref = reference.group(1).strip() if reference else ""
    if reference:
        prompt = prompt.replace(reference.group(0), "", 1)
    options = []
    for index, match in enumerate(option_matches):
        start = match.end()
        end = option_matches[index + 1].start() if index + 1 < len(option_matches) else len(content)
        options.append(pretty(content[start:end].strip()))
    q_html = pretty(prompt.strip())
    context_html = render_mcq_context(current["context"], mcq_images)
    if current["num"] in (215, 216):
        context_html += (
            "<br>চিত্রে H-পরমাণুর ইলেকট্রন n &gt; 2 শক্তিস্তর থেকে "
            "n = 2 শক্তিস্তরে ধাপান্তরিত হয়।"
        )
    if context_html:
        q_html = context_html + q_html
    solve = "".join(
        paragraph(line, mcq_images) for line in current["solutions"] if line.strip()
    )
    items.append(
        {
            "num": current["num"],
            "topic": current["topic"],
            "q": q_html,
            "ref": ref,
            "options": options,
            "answer": current["answer"],
            "solve": solve,
        }
    )


for row in mcq_rows:
    question = MCQ_Q_RE.match(row)
    context_numbers = [
        number(value) for value in re.findall(r"[০-৯]+", row)
        if 172 <= number(value) <= 241
    ]
    is_context = row.startswith("■") or (
        "উত্তর" in row and len(context_numbers) >= 2
    )
    if question:
        finish_mcq()
        qnum = number(question.group(1))
        use_context = context if context_range and context_range[0] <= qnum <= context_range[1] else []
        if context_range and qnum > context_range[1]:
            context, context_range = [], None
        first = question.group(2).strip()
        current = {
            "num": qnum,
            "topic": topic,
            "first_line": first,
            "question_lines": [first],
            "solutions": [],
            "answer": None,
            "context": use_context,
        }
        continue
    if row in TOPICS:
        finish_mcq()
        current = None
        topic = row
        context, context_range = [], None
        continue
    if is_context:
        finish_mcq()
        current = None
        context = [row]
        context_range = (min(context_numbers), max(context_numbers)) if context_numbers else (0, 0)
        continue
    if context_range and current is None:
        context.append(row)
        continue
    if current is None:
        continue
    answer_match = MCQ_ANSWER_RE.search(row)
    if answer_match:
        current["answer"] = LETTERS.index(answer_match.group(1))
        solve_match = re.search(r"Solve\s*:\s*(.*)$", row, re.I)
        if solve_match and solve_match.group(1).strip():
            current["solutions"].append(solve_match.group(1).strip())
        continue
    if current["answer"] is None:
        current["question_lines"].append(row)
    else:
        current["solutions"].append(row)
finish_mcq()

cq_rows = source_lines(STATE / "lecture2-cq-source.txt")
cq_questions = []
cq_images = {}
current = None


def finish_cq():
    if current is None:
        return
    cq_questions.append(
        {
            "num": current["num"],
            "ref": current["ref"],
            "parts": current["parts"],
            "stimulus": render_stimulus(current["stimulus"], cq_images),
            "answer": "".join(
                paragraph(line, cq_images) for line in current["answer"] if line.strip()
            ),
        }
    )


for row in cq_rows:
    header = CQ_Q_RE.match(row)
    if header:
        finish_cq()
        current = {
            "num": int(header.group(1)),
            "ref": header.group(2).strip(),
            "parts": [],
            "stimulus": [],
            "answer": [],
            "answer_started": False,
            "image_count": 0,
        }
        continue
    if current is None:
        continue
    part = CQ_PART_RE.match(row)
    if part:
        label, prompt = part.group(1), part.group(2).strip()
        marks = ""
        mark = re.search(r"\s+([০-৯])\s*$", prompt)
        if mark:
            marks = mark.group(1)
            prompt = prompt[:mark.start()].rstrip()
        if current["parts"] and current["answer_started"]:
            current["answer"].append("<p><strong>(" + html.escape(label) + ")</strong></p>")
        current["parts"].append({"label": label, "prompt": prompt, "marks": marks})
        current["answer_started"] = True
        continue
    if row.startswith("সমাধান:"):
        current["answer_started"] = True
        continue
    for filename in image_names(row):
        current["image_count"] += 1
        extension = filename.rsplit(".", 1)[-1]
        cq_images[filename] = (
            f"{CQ_IMAGE_ROOT}/cq-{current['num']:02d}/"
            f"image-{current['image_count']:02d}.{extension}"
        )
    if current["answer_started"]:
        current["answer"].append(row)
    else:
        current["stimulus"].append(row)
finish_cq()

missing_mcq = [
    q["num"] for q in items
    if q["answer"] is None or len(q["options"]) != 4 or not q["topic"]
]
missing_cq = [q["num"] for q in cq_questions if not q["parts"] or not q["answer"]]
print("MCQ coverage:", len(items), "questions", "missing:", missing_mcq)
print("CQ coverage:", len(cq_questions), "questions", "missing:", missing_cq)
print("MCQ figures:", len(mcq_images), "CQ figures referenced:", len(cq_images))
if len(items) != 70 or [q["num"] for q in items] != list(range(172, 242)):
    raise SystemExit("Incorrect MCQ coverage")
if len(cq_questions) != 28 or [q["num"] for q in cq_questions] != list(range(1, 29)):
    raise SystemExit("Incorrect CQ coverage")
if missing_mcq or missing_cq or len(cq_images) != 28:
    raise SystemExit("Incomplete content extraction")

mcq_data = {
    "title": TITLE,
    "drive": "",
    "source": "Gunogoto_Rosayon_MCQ_172-241.docx",
    "mcq": items,
}
cq_data = {
    "title": TITLE,
    "drive": "",
    "source": "Lecture-02_CQ_Full_Solution.docx",
    "topics": [
        {
            "id": "t-01",
            "title": "T-01: হাইড্রোজেন পরমাণুর বর্ণালি",
            "questions": cq_questions,
        }
    ],
}
(ROOT / f"data/{CHAPTER}/{LECTURE}.json").write_text(
    json.dumps(mcq_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)
(ROOT / f"data/{CHAPTER}/{LECTURE}-cq.json").write_text(
    json.dumps(cq_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)
print("Rebuilt MCQ and CQ JSON from extracted source text.")
