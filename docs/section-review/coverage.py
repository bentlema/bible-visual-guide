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
    David='ruth/david',
    Messenger='2-samuel/the-young-amalekite-who-brought-sauls-insignia-to-david',
    Attendant='2-samuel/davids-attendant-who-struck-the-amalekite',
)


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def audit(pce, inventory):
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
    print(len(people), 'people', prompts, 'frontal checksums', dict(states))
    for book, slug, end in [('Le', 'leviticus', 27), ('Nu', 'numbers', 36), ('2Sa', '2-samuel', 1)]:
        expected = [(ch, v) for ch in range(1, end+1) for v in chapters[book, ch]]
        actual = []
        cast = set()
        scenes = (HERE / (slug + '.txt')).read_text(encoding='utf8').splitlines()
        for line in scenes:
            head, brief = line.split(' | ', 1)
            ref, *names = head.split()
            require(brief.strip() and names, line)
            chapter, bounds = ref.split(':')
            first, _, last = bounds.partition('-')
            require(int(first) <= int(last or first), ref)
            actual.extend((int(chapter), i) for i in range(int(first), int(last or first)+1))
            for name in ([] if names == ['-'] else names):
                person = people[CAST[name]]
                cast.add(name)
                if book in ('Le', 'Nu'):
                    require(person['state'] == 'approved' and any(
                        p['decision'] == 'approved' for p in person['portraits']), name)
        require(actual == expected, slug)
        print(slug, len(scenes), 'drafts', len(actual), 'verses',
              sorted(n for n in cast if people[CAST[n]]['state'] != 'approved'), 'awaiting approval')


if __name__ == '__main__':
    audit(Path(sys.argv[1]), Path(sys.argv[2]))
