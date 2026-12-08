import html
import json
import re
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path


ROOT = Path(r"F:\tution element\Lectures\hsc-chemistry\hsc-chemistry")
CHAPTER = "gunogoto-roshayon"
LECTURE = "lecture-2"
TITLE = "লেকচার ০২ : হাইড্রোজেন পরমাণুর বর্ণালি"
SOURCES = {
    "mcq": Path(r"C:\Users\Abir Abdullah\Downloads\Gunogoto_Rosayon_MCQ_172-241.docx"),
    "cq": Path(r"C:\Users\Abir Abdullah\Downloads\Lecture-02_CQ_Full_Solution.docx"),
}
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
NS = {"w": W[1:-1], "a": A[1:-1]}
BENGALI_DIGITS = "০১২৩৪৫৬৭৮৯"
ANSWER_LETTERS = "কখগঘ"
QUESTION_RE = re.compile(r"^([\u09e6-\u09ef0-9]{2,3})\.\s*")
ANSWER_RE = re.compile(r"উত্তর\s*[.:ঃ]?\s*([কখগঘ])")
OPTION_RE = re.compile(r"\(([কখগঘ])\)")


def to_int(text):
    return int("".join(str(BENGALI_DIGITS.index(c)) if c in BENGALI_DIGITS else c for c in text))


def read_document(path):
    paragraphs = []
    with zipfile.ZipFile(path) as archive:
        root = ET.fromstring(archive.read("word/document.xml"))
        relationships = ET.fromstring(archive.read("word/_rels/document.xml.rels"))
        relmap = {item.attrib["Id"]: item.attrib["Target"] for item in relationships}
        for paragraph in root.findall(".//w:p", NS):
            segments = []
            raw_parts = []
            for run in paragraph.findall(".//w:r", NS):
                run_parts = []
                for node in run.iter():
                    if node.tag in (W + "t", W + "instrText"):
                        run_parts.append(node.text or "")
                    elif node.tag == W + "tab":
                        run_parts.append(" ")
                    elif node.tag in (W + "br", W + "cr"):
                        run_parts.append("\n")
                value = "".join(run_parts)
                if not value:
                    continue
                props = run.find("./w:rPr", NS)
                style = {"bold": False, "italic": False, "vertical": ""}
                if props is not None:
                    style["bold"] = props.find("./w:b", NS) is not None
                    style["italic"] = props.find("./w:i", NS) is not None
                    vertical = props.find("./w:vertAlign", NS)
                    if vertical is not None:
                        style["vertical"] = vertical.attrib.get(W + "val", "")
                segments.append({"text": value, "style": style})
                raw_parts.append(value)
            raw = "".join(raw_parts)
            start = len(raw) - len(raw.lstrip())
            end = len(raw.rstrip())
            segments = slice_segments(segments, start, end)
            text = raw[start:end]
            images = []
            for blip in paragraph.findall(".//a:blip", NS):
                rid = blip.attrib.get(R + "embed")
                target = relmap.get(rid)
                if target:
                    filename = target.split("/")[-1]
                    images.append((rid, filename, archive.read("word/" + target)))
            if text or images:
                paragraphs.append({"text": text, "segments": segments, "images": images})
    return paragraphs


def slice_segments(segments, start, end):
    output = []
    cursor = 0
    for segment in segments:
        text = segment["text"]
        left, right = max(start, cursor), min(end, cursor + len(text))
        if left < right:
            output.append({"text": text[left - cursor:right - cursor], "style": segment["style"]})
        cursor += len(text)
    return output


def rich_text(segments, start=0, end=None):
    if end is None:
        end = sum(len(segment["text"]) for segment in segments)
    cursor = 0
    output = []
    for segment in segments:
        text = segment["text"]
        left, right = max(start, cursor), min(end, cursor + len(text))
        cursor += len(text)
        if left >= right:
            continue
        value = html.escape(text[left - (cursor - len(text)):right - (cursor - len(text))], quote=False)
        value = value.replace("\n", "<br>")
        style = segment["style"]
        if style.get("vertical") == "superscript":
            value = "<sup>" + value + "</sup>"
        elif style.get("vertical") == "subscript":
            value = "<sub>" + value + "</sub>"
        if style.get("italic"):
            value = "<em>" + value + "</em>"
        if style.get("bold"):
            value = "<strong>" + value + "</strong>"
        output.append(value)
    return "".join(output)


def paragraph_html(paragraph, image_src):
    content = rich_text(paragraph["segments"])
    images = []
    for rid, _filename, _data in paragraph["images"]:
        src = image_src.get(rid)
        if src:
            images.append(
                '<img src="' + html.escape(src, quote=True)
                + '" alt="ডায়াগ্রাম" loading="lazy">'
            )
    if images:
        content += ("<br>" if content else "") + "<br>".join(images)
    return "<p>" + content + "</p>" if content else ""


def combine(paragraphs):
    text = ""
    segments = []
    for index, paragraph in enumerate(paragraphs):
        if index:
            text += "\n"
            segments.append({"text": "\n", "style": {}})
        text += paragraph["text"]
        segments.extend(paragraph["segments"])
    return text, segments


def trim_range(text, start, end):
    while start < end and text[start].isspace():
        start += 1
    while end > start and text[end - 1].isspace():
        end -= 1
    return start, end


def heading_numbers(text):
    values = re.findall(r"[\u09e6-\u09ef0-9]+", text)
    return [to_int(value) for value in values]


def finalize_mcq(current, output, image_src):
    if current is None:
        return
    joined, segments = combine(current["question_paragraphs"])
    option_matches = list(OPTION_RE.finditer(joined))
    q_end = option_matches[0].start() if option_matches else len(joined)
    intro = joined[:q_end]
    reference = re.search(r"\s*\[([^\]]+)\]\s*$", intro)
    ref = ""
    if reference:
        ref = reference.group(1).strip()
        q_end = reference.start()
    q_start, q_end = trim_range(joined, 0, q_end)
    question = rich_text(segments, q_start, q_end)
    options = []
    for index, match in enumerate(option_matches):
        start = match.end()
        end = option_matches[index + 1].start() if index + 1 < len(option_matches) else len(joined)
        start, end = trim_range(joined, start, end)
        options.append(rich_text(segments, start, end))
    context = "".join(paragraph_html(p, image_src) for p in current["context"])
    if context:
        question = context + "<br>" + question
    solutions = []
    for paragraph in current["solve_paragraphs"]:
        if "override" in paragraph:
            solutions.append("<p>" + paragraph["override"] + "</p>")
        else:
            value = paragraph_html(paragraph, image_src)
            if value:
                solutions.append(value)
    output.append(
        {
            "num": current["num"],
            "topic": current["topic"],
            "q": question,
            "ref": ref,
            "options": options,
            "answer": current["answer_index"],
            "solve": "".join(solutions),
        }
    )


mcq_paragraphs = read_document(SOURCES["mcq"])
mcq_topics = {
    "তড়িৎ চুম্বকীয় বর্ণালি",
    "হাইড্রোজেন বর্ণালি",
    "UV রশ্মির ব্যবহার",
    "IR, MRI রশ্মির ব্যবহার",
}
def is_context(text):
    numbers = [n for n in heading_numbers(text) if 172 <= n <= 241]
    return text.startswith(chr(0x25A0)) or (len(numbers) >= 2 and "উত্তর" in text)


mcq_image_src = {}
mcq_image_outputs = {}
active_group = None
active_group_end = None
for paragraph in mcq_paragraphs:
    text = paragraph["text"].strip()
    if is_context(text):
        numbers = [n for n in heading_numbers(text) if 172 <= n <= 241]
        active_group = min(numbers) if numbers else None
        active_group_end = max(numbers) if numbers else active_group
    elif QUESTION_RE.match(text):
        number = to_int(QUESTION_RE.match(text).group(1))
        if active_group_end is not None and number > active_group_end:
            active_group = active_group_end = None
    if active_group is not None:
        for index, (rid, filename, data) in enumerate(paragraph["images"], 1):
            extension = filename.rsplit(".", 1)[-1]
            path = (
                f"assets/images/{CHAPTER}/{LECTURE}/mcq-{active_group}/"
                f"image-{index:02d}.{extension}"
            )
            mcq_image_src[rid] = path
            mcq_image_outputs[path] = data

mcq_items = []
current_topic = ""
current = None
active_context = None
for paragraph in mcq_paragraphs:
    text = paragraph["text"].strip()
    question_match = QUESTION_RE.match(text)
    if question_match:
        finalize_mcq(current, mcq_items, mcq_image_src)
        number = to_int(question_match.group(1))
        context = []
        if active_context and active_context["start"] <= number <= active_context["end"]:
            context = active_context["paragraphs"]
        elif active_context and number > active_context["end"]:
            active_context = None
        current = {
            "num": number,
            "topic": current_topic,
            "question_paragraphs": [paragraph],
            "solve_paragraphs": [],
            "answer_index": None,
            "context": context,
        }
        continue
    if text in mcq_topics:
        finalize_mcq(current, mcq_items, mcq_image_src)
        current = None
        current_topic = text
        active_context = None
        continue
    if is_context(text):
        finalize_mcq(current, mcq_items, mcq_image_src)
        current = None
        numbers = [n for n in heading_numbers(text) if 172 <= n <= 241]
        start = min(numbers) if numbers else 0
        end = max(numbers) if numbers else start
        active_context = {"start": start, "end": end, "paragraphs": [paragraph]}
        continue
    if active_context is not None and current is None:
        active_context["paragraphs"].append(paragraph)
        continue
    if current is None:
        continue
    answer_match = ANSWER_RE.search(text)
    if answer_match:
        current["answer_index"] = ANSWER_LETTERS.index(answer_match.group(1))
        solve_match = re.search(r"Solve\s*:\s*", text, re.I)
        if solve_match and solve_match.end() < len(text):
            current["solve_paragraphs"].append(
                {"override": rich_text(paragraph["segments"], solve_match.end(), len(text))}
            )
        continue
    if current["answer_index"] is None:
        current["question_paragraphs"].append(paragraph)
    else:
        current["solve_paragraphs"].append(paragraph)
finalize_mcq(current, mcq_items, mcq_image_src)

cq_paragraphs = read_document(SOURCES["cq"])
cq_items = []
cq_image_src = {}
cq_image_outputs = {}
current = None
cq_header_re = re.compile(r"^(\d{2})\.\s*\[([^\]]+)\]")
part_re = re.compile(r"^\(([কখগঘঙচ])\)\s*")


def finalize_cq(current, output, image_src):
    if current is None:
        return
    output.append(
        {
            "num": current["num"],
            "ref": current["ref"],
            "parts": current["parts"],
            "stimulus": "".join(
                paragraph_html(p, image_src) for p in current["stimulus_paragraphs"]
            ),
            "answer": "".join(current["answer_html"]),
        }
    )


for paragraph in cq_paragraphs:
    text = paragraph["text"].strip()
    header = cq_header_re.match(text)
    if header:
        finalize_cq(current, cq_items, cq_image_src)
        current = {
            "num": int(header.group(1)),
            "ref": header.group(2).strip(),
            "parts": [],
            "stimulus_paragraphs": [],
            "answer_html": [],
            "image_count": 0,
            "answer_started": False,
        }
        continue
    if current is None:
        continue
    part = part_re.match(text)
    if part:
        label = part.group(1)
        prompt = text[part.end():]
        marks_match = re.search(r"\s+([\u09e6-\u09ef0-9])\s*$", prompt)
        marks = ""
        if marks_match:
            marks = marks_match.group(1)
            prompt = prompt[:marks_match.start()].rstrip()
        if current["parts"] and current["answer_started"]:
            current["answer_html"].append(
                "<p><strong>(" + html.escape(label) + ")</strong></p>"
            )
        current["parts"].append({"label": label, "prompt": prompt, "marks": marks})
        current["answer_started"] = True
        continue
    if re.match(r"^সমাধান\s*:", text):
        current["answer_started"] = True
        continue
    for rid, filename, data in paragraph["images"]:
        current["image_count"] += 1
        extension = filename.rsplit(".", 1)[-1]
        path = (
            f"assets/images/{CHAPTER}/{LECTURE}/t-01/"
            f"cq-{current['num']:02d}/image-{current['image_count']:02d}.{extension}"
        )
        cq_image_src[rid] = path
        cq_image_outputs[path] = data
    if current["answer_started"]:
        value = paragraph_html(paragraph, cq_image_src)
        if value:
            current["answer_html"].append(value)
    else:
        if paragraph["text"] or paragraph["images"]:
            current["stimulus_paragraphs"].append(paragraph)
finalize_cq(current, cq_items, cq_image_src)

missing_mcq = [
    item["num"]
    for item in mcq_items
    if item["answer"] is None or len(item["options"]) != 4 or not item["topic"]
]
missing_cq = [
    item["num"] for item in cq_items if not item["parts"] or not item["answer"]
]
print("MCQ count:", len(mcq_items), "image assets:", len(mcq_image_outputs))
print("MCQ missing topic, answer, or four options:", missing_mcq)
print("MCQ topic counts:", {
    topic: sum(item["topic"] == topic for item in mcq_items) for topic in mcq_topics
})
print("CQ count:", len(cq_items), "CQ image assets:", len(cq_image_outputs))
print("CQ missing parts or answer:", missing_cq)

if len(mcq_items) != 70 or [q["num"] for q in mcq_items] != list(range(172, 242)):
    raise SystemExit("Unexpected MCQ number coverage; refusing to write")
if len(cq_items) != 28 or [q["num"] for q in cq_items] != list(range(1, 29)):
    raise SystemExit("Unexpected CQ number coverage; refusing to write")
if len(mcq_image_outputs) != 3 or len(cq_image_outputs) != 28:
    raise SystemExit("Unexpected embedded image coverage; refusing to write")
if missing_mcq or missing_cq:
    raise SystemExit("Incomplete MCQ/CQ extraction; refusing to write")

mcq_json = {
    "title": TITLE,
    "drive": "",
    "source": SOURCES["mcq"].name,
    "mcq": mcq_items,
}
cq_json = {
    "title": TITLE,
    "drive": "",
    "source": SOURCES["cq"].name,
    "topics": [
        {
            "id": "t-01",
            "title": "T-01: হাইড্রোজেন পরমাণুর বর্ণালি",
            "questions": cq_items,
        }
    ],
}

for path, data in {**mcq_image_outputs, **cq_image_outputs}.items():
    target = ROOT / Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
for filename, data in (
    (f"data/{CHAPTER}/{LECTURE}.json", mcq_json),
    (f"data/{CHAPTER}/{LECTURE}-cq.json", cq_json),
):
    (ROOT / filename).write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
print("Wrote Lecture 02 JSON and image assets.")
