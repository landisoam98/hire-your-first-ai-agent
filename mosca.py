"""Mosca management version of the deck: English only, with the seminar parts taken out.

build.py calls build_mosca() after the seminar deck, so both decks come from the same slides:
  slides-mosca/*.html + index-mosca.html, thumbnails in thumbs-mosca/ (made by make_thumbs.py)

Change what Mosca sees here:
  ORDER   the running order, 1 list per section (slide keys as in build.py)
  EDITS   per slide: text swaps in the slide ('html'), its style ('css') or its speaker notes ('notes').
          Each swap must match exactly once, so a changed seminar slide fails loudly instead of drifting.
"""
import copy, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = 'slides-mosca'

ORDER = [
    ('Company intro', ['cover']),
    ('What is an AI Agent?', ['section-ai', 'ai-types', 'how-much-it-read', 'why-agent', 'agent-intro', 'what-is-agent', 'good-vs-bad-agent', 'brain-to-staff']),
    ('SuDu AI', ['imagine', 'video-figure', 'vision', 'the-map', 'five-stages', 'layers-3d']),
    ('The problem', ['section-problem', 'top-5-issues', 'guess-the-order', 'typed-three-times', 'problem-2', 'problem-3', 'problem-4', 'problem-5', 'count-your-number', 'ai-guru', 'new-way']),
    ('SuDu AI', ['section-wms-mes', 'warehouse-5', 'wms-intro', 'wms-supply', 'wms-stock', 'video-wms', 'factory-5']),
    ('SuDu AI', ['faq', 'why-sudu', 'plug-straight-in', 'buy-property', 'plug-deep', 'faq-data-safe', 'faq-hack']),
    ('SuDu AI', 'DEMO'),   # section page, demo note, then the 6 AI Agents (same as the seminar)
    ('SuDu AI', ['meme-pool', 'the-house', 'you-stay-the-boss']),
    ('Questions', ['questions']),
]

EDITS = {
    'cover': {
        'html': [('AI seminar for SQL Account users', 'Specially for Mosca'),
                 ('<p class="meta mono r" style="--d:.8s">18/11/2026 &amp; 19/11/2026<br>Esoft Alor Setar &nbsp;·&nbsp; 10:30 am to 3:30 pm</p>', '')],
        'notes': [('Nothing. The MC welcomes the room and hands over in one sentence. Straight to slide 2.',
                   'Welcome the Mosca management team and thank them for their time. Then straight to slide 2.')]},
    'section-problem': {
        'html': [('<b>Tell us</b><span>your biggest problem</span>', '<b>Top 5 issues</b><span>what we hear most</span>'),
                 ('<b>Top 5 issues</b><span>what we hear most</span></div><div class="st u" style="--d:1.40s">',
                  '<b>Real cases</b><span>how each one starts</span></div><div class="st u" style="--d:1.40s">'),
                 ('<b>Your number</b><span>what it costs you</span>', '<b>The cost</b><span>what it costs you</span>')],
        'notes': [('One: you tell us your biggest problem, right now, on your phone. Two: the top 5 issues we hear most. Three: you put a number on what it costs you."\n\nNext: "Take out your phone."',
                   'One: the top 5 issues we hear most. Two: how each one starts, with real cases. Three: what it costs you."\n\nNext: "Here are the 5 problems we hear in almost every company we visit."')]},
    'top-5-issues': {
        'notes': [('"While your answers come in, here are the five problems', '"Here are the five problems'),
                  ('Do: let the hands go up; it is the same point the poll will make with data.\nNote: issue 5 is our suggestion; swap it for the room\'s top answer if the poll shows something else.\n', '')]},
    'count-your-number': {
        'html': [('3 steps. Here is an example. Then do yours.', '3 steps. Here is an example.')],
        'html_re': [(r'<div class="foot2 r".*?</div></div>', '')],
        'notes': [('"Let\'s put a number on all five problems, your own number. Three steps.', '"Let\'s put a number on all five problems. Here is an example, in 3 steps.'),
                  (' Now work out your rough monthly staff cost and write it in your notes."\n\nDo: one minute of silence. Coaches help with the sums.\n', '"\n\n'),
                  ('Adjust for your audience.', 'Adjust it to Mosca\'s own staff cost.')]},
    'five-stages': {
        'notes': [('This is where most companies in this room are today.', 'This is where most companies are today.')]},
    'video-wms': {
        'html': [('Video: SuDu WMS &middot; seminar preview', 'Video: SuDu WMS &middot; preview')]},
    'faq-data-safe': {
        'notes': [('TO CONFIRM with the product team before the seminar:', 'TO CONFIRM with the product team before the meeting:')]},
    'faq-hack': {
        'notes': [('TO CONFIRM with the product team before the seminar:', 'TO CONFIRM with the product team before the meeting:')]},
    'faq': {
        'notes': [('the 3 questions I get asked the most, at every seminar.', 'the 3 questions I get asked the most.')]},
    'uc-16': {
        'notes': [('Next: "So that is the whole team at work. So what is your next move?"',
                   'Next: "So that is the whole team at work. Now, be honest with me."')]},
    'meme-pool': {
        'notes': [('"Be honest, admins in the room.', '"Be honest.')]},
    'the-house': {
        'notes': [('Next: "So how fast can you go live? 30 days."', 'Next: "And 4 things the AI never does without you."')]},
    'you-stay-the-boss': {
        'notes': [('Now, would this work in your company? Let\'s find out."\n\nNext: "Now, let\'s get into your groups."',
                   'Now, how would this work at Mosca?"\n\nNext: "What would you like to ask?"')]},
    'questions': {
        'html': [('<p class="small r" style="--d:.7s">The seminar ends at 3:30 pm. The SuDu team is here until 5:45 pm.</p>', '')],
        'notes': [('Take questions for about ten minutes, then the lucky draw, then the closing line (slide 33).', 'Take questions.')]},
}


def _swap(text, pairs, where):
    for a, b in pairs:
        assert text.count(a) == 1, ('mosca: %s swap matched %d times' % (where, text.count(a)), a[:80])
        text = text.replace(a, b)
    return text


def build_mosca(by, demo_keys, steps, page, raw_shell):
    """by: {slide key: slide dict} from build.py; demo_keys: the demo section keys in seminar order;
    steps: {slide key: extra Next presses}, as in the seminar deck."""
    out = os.path.join(HERE, OUT)
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        os.remove(os.path.join(out, f))
    order = [(sec, demo_keys if ks == 'DEMO' else ks) for sec, ks in ORDER]
    manifest, n = [], 0
    for sec, ks in order:
        for k in ks:
            s = copy.deepcopy(by[k])
            e = EDITS.get(k, {})
            s['html'] = _swap(s['html'], e.get('html', []), k + ' html')
            for pat, rep in e.get('html_re', []):
                s['html'], c = re.subn(pat, rep, s['html'], count=1, flags=re.S)
                assert c == 1, ('mosca: %s html_re did not match' % k, pat)
            s['css'] = _swap(s['css'], e.get('css', []), k + ' css')
            notes = _swap(s['notes'], e.get('notes', []), k + ' notes')
            n += 1
            name = '%02d-%s' % (n, k)
            with open(os.path.join(out, name + '.html'), 'w') as fh:
                fh.write(page(s['label'] + ' · SuDu AI for Mosca', sec, s['theme'], s['attrs'], s['css'], s['html']))
            item = {'file': '%s/%s.html' % (OUT, name), 'label': s['label'], 'section': sec, 'notes': notes}
            if k in steps:
                item['steps'] = steps[k]
            if os.path.exists(os.path.join(HERE, 'thumbs-mosca', name + '.jpg')):
                item['thumb'] = 'thumbs-mosca/%s.jpg' % name
            manifest.append(item)
    shell = raw_shell.replace('/*MANIFEST*/', json.dumps(manifest, ensure_ascii=False, indent=1))
    shell = shell.replace('Hire Your First AI Agent · click any slide', 'SuDu AI for Mosca · click any slide')
    assert 'SuDu AI for Mosca · click' in shell
    # no Mandarin version of this deck: the L key does nothing here
    shell = re.sub(r"if \(e\.key === 'l' \|\| e\.key === 'L'\) \{[^\n]*?return; \}", '', shell, count=1)
    with open(os.path.join(HERE, 'index-mosca.html'), 'w') as fh:
        fh.write(shell)
    print('mosca: %d slides' % len(manifest))
