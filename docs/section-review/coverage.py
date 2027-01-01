"""Run with Python 3.10+ and local PCE and Bible inventory paths. No network."""
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
CAST = {name: 'exodus/' + name.lower() for name in
        'Moses Aaron Nadab Abihu Eleazar Ithamar Mishael Elzaphan'.split()}
CAST.update(
    Sihon='numbers/sihon-king-of-the-amorites',
    Achan='joshua/achan-son-of-carmi',
    Achsah='joshua/achsah-daughter-of-caleb',
    Adonizedek='joshua/adonizedek-king-of-jerusalem',
    AiKing='joshua/king-of-ai',
    DebirEglon='joshua/debir-king-of-eglon',
    Hoham='joshua/hoham-king-of-hebron',
    Horam='joshua/horam-king-of-gezer',
    JabinHazor='joshua/jabin-king-of-hazor-in-joshua',
    Japhia='joshua/japhia-king-of-lachish',
    JerichoKing='joshua/king-of-jericho',
    JobabMadon='joshua/jobab-king-of-madon',
    Othniel='joshua/othniel-son-of-kenaz',
    Piram='joshua/piram-king-of-jarmuth',
    Rahab='joshua/rahab-of-jericho',
    RahabFather='joshua/father-of-rahab',
    RahabMother='joshua/mother-of-rahab',
    Son='leviticus/son-of-shelomith',
    Israelite='leviticus/israelite-who-strove-with-shelomiths-son',
    Abiram='numbers/abiram-son-of-eliab',
    Balaam='numbers/balaam-son-of-beor',
    Balak='numbers/balak-son-of-zippor',
    Caleb='numbers/caleb-son-of-jephunneh',
    Cozbi='numbers/cozbi-daughter-of-zur',
    Dathan='numbers/dathan-son-of-eliab',
    Eldad='numbers/eldad',
    Gatherer='numbers/sabbath-stick-gatherer',
    Hoglah='numbers/hoglah-daughter-of-zelophehad',
    Joshua='exodus/joshua',
    Korah='exodus/korah-son-of-izhar',
    Mahlah='numbers/mahlah-daughter-of-zelophehad',
    Medad='numbers/medad',
    Milcah='numbers/milcah-daughter-of-zelophehad',
    Miriam='exodus/miriam',
    Noah='numbers/noah-daughter-of-zelophehad',
    Og='numbers/og-king-of-bashan',
    On='numbers/on-son-of-peleth',
    Phinehas='exodus/phinehas-son-of-eleazar',
    Reporter='numbers/young-man-who-reported-prophesying',
    Tirzah='numbers/tirzah-daughter-of-zelophehad',
    Zimri='numbers/zimri-son-of-salu',
    Hobab='numbers/hobab-son-of-raguel',
    Ahinoam='1-samuel/ahinoam-of-jezreel',
    Abigail='1-samuel/abigail-the-carmelitess',
    Abner='1-samuel/abner-son-of-ner',
    Ishbosheth='2-samuel/ishbosheth-son-of-saul',
    Joab='1-samuel/joab-brother-of-abishai',
    Asahel='2-samuel/asahel-brother-of-joab',
    Abishai='1-samuel/abishai-son-of-zeruiah',
    Michal='1-samuel/michal',
    Phalti='1-samuel/phalti-son-of-laish',
    David='ruth/david',
    Messenger='2-samuel/the-young-amalekite-who-brought-sauls-insignia-to-david',
    Attendant='2-samuel/davids-attendant-who-struck-the-amalekite',
)


BOOKS = [('Ge', 'genesis', 50),
         ('Ex', 'exodus', 40),
         ('Le', 'leviticus', 27),
         ('Nu', 'numbers', 36),
         ('De', 'deuteronomy', 34),
         ('Jos', 'joshua', 24),
         ('Jg', 'judges', 21),
         ('Ru', 'ruth', 4),
         ('1Sa', '1-samuel', 31),
         ('2Sa', '2-samuel', 24),
         ('1Ki', '1-kings', 22),
         ('2Ki', '2-kings', 25),
         ('1Ch', '1-chronicles', 29),
         ('2Ch', '2-chronicles', 36),
         ('Ezr', 'ezra', 10),
         ('Ne', 'nehemiah', 13),
         ('Es', 'esther', 10),
         ('Job', 'job', 42),
         ('Ps', 'psalms', 150),
         ('Pr', 'proverbs', 31),
         ('Ec', 'ecclesiastes', 12),
         ('Song', 'song-of-solomon', 8),
         ('Isa', 'isaiah', 66),
         ('Jer', 'jeremiah', 52),
         ('La', 'lamentations', 5),
         ('Eze', 'ezekiel', 48),
         ('Da', 'daniel', 12),
         ('Ho', 'hosea', 14),
         ('Joe', 'joel', 3),
         ('Am', 'amos', 9),
         ('Ob', 'obadiah', 1),
         ('Jon', 'jonah', 4),
         ('Mic', 'micah', 7),
         ('Na', 'nahum', 3),
         ('Hab', 'habakkuk', 3),
         ('Zep', 'zephaniah', 3),
         ('Hag', 'haggai', 2),
         ('Zec', 'zechariah', 14),
         ('Mal', 'malachi', 4),
         ('Mt', 'matthew', 28),
         ('Mr', 'mark', 16),
         ('Lu', 'luke', 24),
         ('Joh', 'john', 21),
         ('Ac', 'acts', 28),
         ('Ro', 'romans', 16),
         ('1Co', '1-corinthians', 16),
         ('2Co', '2-corinthians', 13),
         ('Ga', 'galatians', 6),
         ('Eph', 'ephesians', 6),
         ('Php', 'philippians', 4),
         ('Col', 'colossians', 4),
         ('1Th', '1-thessalonians', 5),
         ('2Th', '2-thessalonians', 3),
         ('1Ti', '1-timothy', 6),
         ('2Ti', '2-timothy', 4),
         ('Tit', 'titus', 3),
         ('Phm', 'philemon', 1),
         ('Heb', 'hebrews', 13),
         ('Jas', 'james', 5),
         ('1Pe', '1-peter', 5),
         ('2Pe', '2-peter', 3),
         ('1Jo', '1-john', 5),
         ('2Jo', '2-john', 1),
         ('3Jo', '3-john', 1),
         ('Jude', 'jude', 1),
         ('Re', 'revelation', 22)]
CODES = {slug.replace('-', ' ').title().replace(' Of ', ' of '): code
         for code, slug, _ in BOOKS}


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def check_family(chapters, people):
    review = json.loads((HERE / 'family-review.json').read_text(encoding='utf8'))
    require(len(CODES) == 66, 'book name collision')

    def citation(ref):
        book, loc = ref.rsplit(' ', 1)
        chapter, span = loc.split(':')
        start, _, stop = span.partition('-')
        require(book in CODES, ref)
        verses = chapters.get((CODES[book], int(chapter)), ())
        require(1 <= int(start) <= int(stop or start) <= len(verses), ref)

    ids = dict(CAST)
    require(not ids.keys() & review['people'].keys(), 'duplicate token')
    ids.update(review['people'])
    for proposal in review['proposals']:
        require(proposal['prompt'].strip() and proposal['evidence'], proposal['id'])
        for ref in proposal['evidence']:
            citation(ref)
    known = set(people) | {p['id'] for p in review['proposals']}
    require(set(ids.values()) <= known, 'unknown identity')
    for item in review.get('anchor_reviews', []):
        require(ids[item['person']] in known and item['reason'].strip(), item)
        require(item['keep'] and item['review'] and not set(item['keep']) & set(item['review']), item)
        for ref in item['keep'] + item['review']:
            citation(ref)
        require(item['action'] in {'propose_reassignment', 'hold', 'reuse_existing'}, item)
        if item['action'] != 'hold' or 'candidate' in item:
            require(ids[item['candidate']] in known and
                    ids[item['candidate']] != ids[item['person']], item)
        else:
            require(item['action'] == 'hold', item)
    seen = set()
    for src, kind, dst, evidence in review['links']:
        citation(evidence)
        key = ids[src], kind, ids[dst]
        require(kind and key not in seen and ids[src] != ids[dst], key)
        seen.add(key)
    print(len(seen), 'proposed links', len(review['proposals']), 'portrait studies')
    studies = {(r['id'], r['stage']) for r in review['proposals']}
    require(len(studies) == len(review['proposals']), 'duplicate study')
    return ids, stage_holds(review, ids, studies)


def stage_holds(review, ids, studies):
    """Expand chapter ranges once for both the audit and export regression tests."""
    holds = {}
    for slug, rules in review['scene_reviews'].items():
        for name, ranges in rules.items():
            for span, stage in ranges.items():
                start, _, end = span.partition('-')
                require((ids[name], stage) in studies, (name, stage))
                for chapter in range(int(start), int(end or start) + 1):
                    key = slug, chapter, name
                    require(key not in holds, key)
                    holds[key] = stage
    return holds


# Owner review overrides an older delegated approval for this exact asset only.
REVISION_HOLDS = frozenset(json.loads(
    (HERE / 'owner-revisions.json').read_text(encoding='utf8')))


def approved_people(people, snapshot):
    """Use the authenticated reader's projection when supplied, never a stale row label."""
    if snapshot is None:
        print('Historical inventory only. Preferred revisions have not been checked.')
        return {key for key, row in people.items() if row['state'] == 'approved'
                and any(p['decision'] == 'approved' and p['asset_id'] not in REVISION_HOLDS
                        for p in row['portraits'])}
    rows = json.loads(snapshot.read_text(encoding='utf8'))['rows']
    require(len(rows) == len(people) and {r['id'] for r in rows} == set(people), 'roster mismatch')
    selected = set()
    for row in rows:
        key = row['id']
        slots = set()
        for item in row['history']:
            if not item['current']:
                continue
            slot = item['stage'], item['slot']
            require(item['status'] == 'approved' and item['id'].startswith(key + '/portraits/')
                    and item['id'] in row['images'] and slot not in slots, (key, slot))
            slots.add(slot)
            if item['slot'] == 'primary' and item['id'] not in REVISION_HOLDS:
                selected.add(key)
    print(len(selected), 'people with a current approved primary portrait after owner holds')
    return selected


def export_cast(slug, chapter, names, ids, holds):
    """Resolve stage holds before combining tokens for the same person."""
    assigned = [] if names == ['-'] else names
    stages = {}
    for name in assigned:
        stage = holds.get((slug, chapter, name))
        if stage:
            labels = stages.setdefault(ids[name], [])
            if stage not in labels:
                labels.append(stage)
    return list(dict.fromkeys(ids[n] for n in assigned)), stages


def review_group(names, held):
    if held:
        return 'flagged'
    return 'unassigned' if names == ['-'] else 'cast_match'


def check_genesis_ranges(scenes):
    """Preserve the approved reading-map boundaries independently of verse totals."""
    path = HERE.parents[1] / 'catalog' / 'genesis-scene-plan.json'
    plan = json.loads(path.read_text(encoding='utf8'))['scenes']
    require(len(scenes) == len(plan), 'Genesis reading-map count')
    for row, scene in zip(scenes, plan):
        chapter, start, end = (scene[key] for key in ('chapter', 'verse_start', 'verse_end'))
        require(row.split()[0] == f'{chapter}:{start}-{end}', scene['id'])
        require(scene['id'] == f'genesis-{chapter:03d}-v{start:03d}-v{end:03d}', scene['id'])


def check_job_cast(scenes):
    """Check the named dialogue and household roles independently of verse counts."""
    speakers = {
        'EliphazUz': (4, 5, 15, 22),
        'BildadUz': (8, 18, 25),
        'ZopharUz': (11, 20),
        'ElihuUz': (32, 33, 34, 35, 36, 37),
    }
    required = {
        '1:13-19': {'OxNews', 'FireNews', 'CamelNews', 'HouseNews'},
        '2:11-13': {'EliphazUz', 'BildadUz', 'ZopharUz'},
        '42:7-9': {'EliphazUz', 'BildadUz', 'ZopharUz', 'JobAsh'},
        '42:13-15': {'JobRestored', 'JemimaUz', 'KeziaUz', 'KerenUz'},
    }
    for line in scenes:
        ref, *names = line.split(' | ', 1)[0].split()
        chapter = int(ref.split(':')[0])
        cast = set(names)
        for token, chapters in speakers.items():
            if chapter in chapters:
                require(token in cast, ('Job speaker', ref, token))
        if ref in required:
            require(required.pop(ref) <= cast, ('Job participants', ref))
        if ref in ('2:11-13', '42:7-9'):
            require('ElihuUz' not in cast, ('Job three friends', ref))
        if chapter < 42:
            require(cast.isdisjoint({'JemimaUz', 'KeziaUz', 'KerenUz'}),
                    ('Job later household', ref))
        if chapter == 42:
            require('EldestUz' not in cast, ('Job earlier household', ref))
    require(not required, ('Job scene references', sorted(required)))


def index_treatments(register, books):
    """Validate and index one treatment per uncast range for the private reader."""
    allowed = {"landscape", "map", "sign", "unresolved", "register", "community",
               "instruction", "ritual", "route", "objects", "poetry", "oracle", "vision", "letter", "quotation"}
    require(set(register) == set(books), "treatment book coverage mismatch")
    index = {}
    for book, groups in register.items():
        index[book] = {}
        expected = {f"{chapter}:{start}-{end}" for chapter, start, end, _, cast, _ in books[book]
                    if not cast}
        seen = index[book]
        for group, refs in groups.items():
            require(group in allowed and isinstance(refs, list) and refs, "invalid treatment")
            for ref in refs:
                require(ref in expected and ref not in seen, f"{book} {ref} treatment conflict")
                seen[ref] = group
        require(set(seen) == expected, f"{book} missing treatment")
    return index


def scene_links(books, links):
    """Validate editorial cross-references without inferring identity or chronology."""
    refs = {f"{book} {chapter}:{first}-{last}" for book, scenes in books.items()
            for chapter, first, last, *_ in scenes}
    require(isinstance(links, list), "invalid scene links")
    seen = set()
    for edge in links:
        require(isinstance(edge, list) and len(edge) == 3 and
                all(isinstance(x, str) for x in edge), "invalid scene link")
        source, kind, target = edge
        pair = frozenset((source, target))
        require(source in refs and target in refs and len(pair) == 2 and pair not in seen,
                "unknown, repeated or circular scene link")
        require(kind in {"parallel", "recalls", "continues", "fulfills_oath", "route"},
                "unknown scene link type")
        seen.add(pair)
    return links


def audit(pce, inventory, snapshot=None, export=None):
    books = {}
    stage_index = {}
    raw = pce.read_bytes()
    require(hashlib.sha256(raw).hexdigest() ==
            'ff6be20054adb077ab4e3ba27268a81ad9bf17fed02009393f5ce237f9c424e5', 'PCE')
    chapters = defaultdict(list)
    for line in raw.decode('cp1252').splitlines():
        if line.strip():
            book, coordinate, _ = line.split(' ', 2)
            ch, verse = map(int, coordinate.split(':'))
            chapters[book, ch].append(verse)
    require(len(chapters) == 1189 and sum(map(len, chapters.values())) == 31102, 'canon')
    people = {}
    states = Counter()
    prompts = 0
    for row in json.loads(inventory.read_text(encoding='utf8'))['characters']:
        key = row['id']
        require(key not in people, key)
        people[key] = row
        states[row['state']] += 1
        front = row.get('frontal')
        if front:
            require(front['prompt'].strip() and hashlib.sha256(front['prompt'].encode()).hexdigest()
                    == front['prompt_sha256'], key)
            prompts += 1
    approved = approved_people(people, snapshot)
    ids, holds = check_family(chapters, people)
    print(len(people), 'people', prompts, 'frontal checksums', dict(states))
    totals = Counter()
    covered = set()
    seen_books = set()
    for book, slug, end in BOOKS:
        require(book not in seen_books, book)
        seen_books.add(book)
        require((book, end) in chapters, (book, end))
        expected = [(ch, v) for ch in range(1, end+1) for v in chapters[book, ch]]
        actual = []
        cast = set()
        stage_review = set()
        scenes = (HERE / (slug + '.txt')).read_text(encoding='utf8').splitlines()
        if slug == 'genesis':
            check_genesis_ranges(scenes)
        if slug == 'job':
            check_job_cast(scenes)
        review_required = set()
        matches = []
        title = slug.replace('-', ' ').title().replace('Of Solomon', 'of Solomon')
        books[title] = []
        stage_index[title] = {}
        for line in scenes:
            head, brief = line.split(' | ', 1)
            ref, *names = head.split()
            require(brief.strip() and names, line)
            require(len(set(names)) == len(names) and ('-' not in names or names == ['-']), line)
            chapter, bounds = ref.split(':')
            first, _, last = bounds.partition('-')
            require(int(first) <= int(last or first), ref)
            actual.extend((int(chapter), i) for i in range(int(first), int(last or first)+1))
            for name in ([] if names == ['-'] else names):
                key = slug, int(chapter), name
                if key in holds:
                    stage_review.add(ref)
                    if ids[name] not in people:
                        continue
                require(ids[name] in people, name)
                cast.add(name)
                if ids[name] not in approved:
                    review_required.add(ref)
                if book in ('Le', 'Nu', 'De', 'Jos'):
                    require(ids[name] in approved, name)
            if export is not None:
                assigned, pending = export_cast(slug, int(chapter), names, ids, holds)
                if pending:
                    key = f"{int(chapter)}:{int(first)}-{int(last or first)}"
                    stage_index[title][key] = pending
                books[title].append([int(chapter), int(first), int(last or first), brief,
                                     assigned, list(pending)])
            group = review_group(names, ref in stage_review or ref in review_required)
            totals[group] += 1
            if group == 'cast_match':
                matches.append(ref)
        require(actual == expected, slug)
        if matches and snapshot is not None:
            print(slug, 'prioritize for editorial review', ' '.join(matches))
        covered.update((book, ch) for ch in range(1, end + 1))
        totals.update(drafts=len(scenes), verses=len(actual))
        print(slug, len(scenes), 'drafts', len(actual), 'verses',
              len(stage_review), 'sections with portrait studies pending',
              len(review_required | stage_review), 'sections with any tracked cast hold',
              sorted(n for n in cast if ids[n] not in approved), 'awaiting approval')

    remaining = sum(len(v) for key, v in chapters.items() if key not in covered)
    require(totals['verses'] + remaining == 31102, 'verse accounting')
    complete_ranges = {book for book in seen_books
                       if all(key in covered for key in chapters if key[0] == book)}
    require(len(complete_ranges) == len(seen_books) == 66 and covered == set(chapters)
            and remaining == 0, 'incomplete canonical coverage')
    print('Section drafts only:', totals['drafts'], 'drafts covering', totals['verses'],
          'verses in', len(covered), 'chapters,', len(complete_ranges), 'whole books.')
    print(totals['flagged'], 'drafts with tracked portrait holds. All drafts need editorial review.')
    require(totals['cast_match'] + totals['unassigned'] + totals['flagged'] == totals['drafts'],
            'draft accounting')
    print(totals['cast_match'], 'drafts with matching tracked cast in',
          'historical inventory' if snapshot is None else 'reader snapshot',
          'and', totals['unassigned'], 'without individual cast tokens.')
    print('Outside this register:', len(chapters) - len(covered), 'chapters,', remaining, 'verses.')
    if export is not None:
        require(snapshot is not None and len(books) == 66, 'export requires full audit')
        source = json.loads((HERE / 'scene-treatments.json').read_text(encoding='utf8'))
        treatments = index_treatments(source, books)
        with export.open('x', encoding='utf8') as out:
            json.dump({'schema': 1, 'books': books, 'treatments': treatments,
                       'stages': stage_index,
                       'links': scene_links(books, json.loads(
                           (HERE / 'scene-links.json').read_text(encoding='utf8')))}, out,
                      ensure_ascii=False, separators=(',', ':'))
    return totals


if __name__ == '__main__':
    audit(*map(Path, sys.argv[1:]))
