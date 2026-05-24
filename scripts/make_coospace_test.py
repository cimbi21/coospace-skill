#!/usr/bin/env python3

import io
import json
import os
import random
import shutil
import sys
import zipfile
from argparse import ArgumentParser
from random import choice, randint, sample
from xml.sax.saxutils import XMLGenerator
from xml.sax.xmlreader import AttributesImpl

from PIL import Image
from pygments import highlight
from pygments.formatters import ImageFormatter
from pygments.lexers import get_lexer_by_name
from pygments.util import ClassNotFound
from ruamel.yaml import YAML

# Default language when a question/topic does not specify one. Kept as
# "python" for backwards compatibility with the original behaviour.
DEFAULT_LANGUAGE = "python"


def resolve_font(preferred="Consolas"):
    """Pick a monospace font that Pygments' ImageFormatter can actually load.

    The original script hardcoded "Consolas", which is absent on most Linux
    boxes and raises FontNotFound. Try the preferred font first, then fall
    back to common cross-platform monospace fonts so rendering never breaks.
    """
    from pygments.formatters.img import FontManager, FontNotFound
    candidates = [preferred, "DejaVu Sans Mono", "Liberation Mono",
                  "Noto Sans Mono", "Courier New", "monospace"]
    for name in candidates:
        try:
            FontManager(name, 14)
            return name
        except FontNotFound:
            continue
    # Let ImageFormatter use its built-in default as a last resort.
    return preferred


def resolve_lexer(language):
    """Return a Pygments lexer for the given language name.

    Accepts any name/alias Pygments knows (python, java, c, cpp, javascript,
    csharp, etc.). Falls back to the default language if unknown so the run
    never crashes on a typo — it just renders with the default highlighter.
    """
    try:
        return get_lexer_by_name(language)
    except ClassNotFound:
        return get_lexer_by_name(DEFAULT_LANGUAGE)

qtypes = {
    'single': "SingleChoice", #TODO
    'multiple': "MultiChoice",
    'multi': "MultiChoice",
    'truefalse': 7, #TODO
    'code': "MultiChoice",
}

zip = False

parser = ArgumentParser(description='''
    Generate CooSpace-style random question groups for topics listed in a
    meta-question bank. Each topic will have its own XML file that can be
    imported into the question bank of CooSpace, forming there a separate
    folder. Each XML file will contain randomly selected questions from the
    topic of randomly selected type (single selection, multiple selection,
    true/false) and with correct and incorrect answers randomly selected from
    the possibilities.
    ''')
parser.add_argument('file',
                    help='a meta-question bank YAML file to generate XML files from')
parser.add_argument('-p', '--prefix', metavar='STR', default='',
                    help='prefix to use in the title of the generated questions and in the name of the generated XML files (default: none)')
parser.add_argument('-q', '--questions', metavar='NUM', type=int, default=1,
                    help='number of questions to generate for each topic (default: %(default)s)')
parser.add_argument('-a', '--answers', metavar='NUM', type=int, default=4,
                    help='number of answers in single and multiple selections (default: %(default)s)')
parser.add_argument('--seed', metavar='NUM', type=int,
                    help='set random seed to allow reproduction of results')
parser.add_argument('--absolute', action='store_true',
                    default=False, help='Use only absolute paths in the YAML')
args = parser.parse_args()

def escape_code_chars(text):
    text = text.replace('<=', '&lt;=')
    text = text.replace('>=', '&gt;=')
    text = text.replace('<', '&lt;')
    text = text.replace('>', '&gt;')
    return text

if args.prefix:
    args.prefix += '-'

if args.seed is None:
    args.seed = random.getrandbits(64)
    sys.argv.append('--seed={seed}'.format(seed=args.seed))
random.seed(args.seed)

yaml = YAML()

with open(args.file, 'r', encoding="utf-8") as ymlf:
    qbank = yaml.load(ymlf.read())

for topic in qbank['topics']:
    os.makedirs(os.path.join("temp",topic["topic"]), exist_ok=True)
    for qnr in range(1, args.questions + 1):
        os.makedirs(os.path.join("temp",topic["topic"], f"{topic['topic']}_{str(qnr)}"), exist_ok=True)
        with open(os.path.join("temp",topic["topic"], f"{topic['topic']}_{str(qnr)}", 'Questions.xml'), 'w', encoding="utf-8") as xmlf:
            gen = XMLGenerator(xmlf, encoding='utf-8', short_empty_elements=True)

            def startElement(name, attrs={}, indent=0, nl=True):
                if nl:
                    gen.ignorableWhitespace('\n')
                if indent:
                    gen.ignorableWhitespace('  ' * indent)
                gen.startElement(name, AttributesImpl(attrs))


            def endElement(name, indent=0, nl=True):
                if nl:
                    gen.ignorableWhitespace('\n')
                if indent:
                    gen.ignorableWhitespace('  ' * indent)
                gen.endElement(name)

            startDocument = gen.startDocument
            endDocument = gen.endDocument
            characters = gen.characters

            question = choice(topic['questions'])
            qtype = question['type']
            if qtype not in qtypes:
                parser.error('%s not in %s' % (qtype, set(qtypes.keys())))
            startElement('Questions', attrs={'v': "1"})
            startElement(qtypes[qtype], indent=1, attrs={
                'Id': str(qnr),
                'TotalScore': str(float(topic['score']))
            })


            if qtype == 'single':
                pass
                #TODO

            elif qtype == 'multiple' or qtype == 'multi' or qtype == "code":

                if qtype == "code":
                    os.makedirs(os.path.join("temp",topic["topic"], f"{topic['topic']}_{str(qnr)}","Files"),exist_ok=True)
                    os.makedirs(os.path.join("temp",topic["topic"], f"{topic['topic']}_{str(qnr)}", "Files",str(qnr)),exist_ok=True)
                    file_path = os.path.join(os.path.dirname(args.file), question['file'])
                    if args.absolute:
                        file_path = question['file']
                    with open(file_path, "r", encoding="utf-8") as f:
                        code = f.readlines()
                        # Highlight specific lines
                    hl_lines = []
                    code_processed = []
                    for index, line in enumerate(code, start=1):
                        if line.strip().endswith("//*"):
                            hl_lines.append(index)
                            line = f"{line[:-4]}\n"
                        code_processed.append(line)
                    code = ''.join(code_processed)

                    formatter = ImageFormatter(
                        font_name=resolve_font("Consolas"),  # VSCode default font, with fallback
                        font_size=14,
                        line_numbers=True,
                        hl_lines=hl_lines,
                        hl_color="#bbe0fc",
                        line_number_bg="#f8f8f8",  # Light gray background
                        line_number_fg="#237893",  # VSCode light theme line number color
                        image_pad=15,
                        line_pad=2,
                        line_number_separator=True,
                        line_number_pad=6
                    )
                    language = question.get('language',
                                           topic.get('language', DEFAULT_LANGUAGE))
                    lexer = resolve_lexer(language)
                    image_data = highlight(code, lexer, formatter)
                    image = Image.open(io.BytesIO(image_data))
                    image.save(os.path.join("temp",topic["topic"], f"{topic['topic']}_{str(qnr)}", "Files", str(qnr), f"{question['id']}.png"))

                startElement('QuestionHtml', indent=2)
                startElement('p', nl=False)
                characters(question['question'])
                endElement('p', nl=False)
                if qtype == "code":
                    startElement('p', nl=False)
                    startElement("img", attrs ={
                        'src': f"fileid:{qnr}",
                        'alt': ''
                    })
                    endElement('img', nl=False)
                    endElement('p', nl=False)
                endElement('QuestionHtml', nl=False)

                incorrect_rand = 0
                if args.answers - len(question['incorrect']) > 0:
                    incorrect_rand = args.answers - len(question['incorrect'])
                corrects = randint(incorrect_rand, min(args.answers, len(question['correct'])))
                data = {"Options" : list(), "RandomOrder":True}
                answers = {"Answers" : dict()}
                for anr, correct in enumerate(sample(question['correct'], corrects)):
                    correct = escape_code_chars(correct)
                    data['Options'].append({"Id": anr + 1, "Value": f"<p>{correct}</p>"})
                    answers["Answers"][str(anr + 1)] = True
                for anr, incorrect in enumerate(sample(question['incorrect'], args.answers - corrects)):
                    incorrect = escape_code_chars(incorrect)
                    data['Options'].append({"Id": anr + corrects + 1, "Value": f"<p>{incorrect}</p>"})
                    answers["Answers"][str(anr + corrects + 1)] = False
                startElement("Data",indent=2)
                characters(json.dumps(data))
                endElement("Data", nl=False)
                startElement("ValidAnswer", indent=2)
                characters(json.dumps(answers))
                endElement("ValidAnswer", nl=False)
                if qtype == "code":
                    startElement("Refs",indent=2)
                    startElement("file",indent=3)
                    characters(str(qnr))
                    endElement("file", nl=False)
                    endElement("Refs", indent=2)
                endElement(qtypes[qtype],indent=1)


            elif qtype == 'truefalse':
                pass
                #TODO

            endElement('Questions')
            endDocument()
    with zipfile.ZipFile(os.path.join(f'{topic["topic"]}.zip'), 'w',
                             compression=zipfile.ZIP_DEFLATED,
                             compresslevel=9) as zf_topic:

        folders = os.listdir(os.path.join("temp",topic["topic"]))
        for f in folders:
            shutil.make_archive(f'{os.path.join("temp",topic["topic"], f)}', 'zip', f'{os.path.join("temp",topic["topic"], f)}')
            zf_topic.write(f'{os.path.join("temp",topic["topic"], f)}.zip',f'{os.path.join(topic["topic"],f)}.cgqn')
            os.remove(f'{os.path.join("temp",topic["topic"], f)}.zip')

shutil.rmtree(os.path.join("temp"))

