"""Compare KJV register counts without treating aligned names as shared person IDs."""
from pathlib import Path
import re
import sys

numbers = dict(zip('one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split(), range(1,20)))
numbers.update(zip('twenty thirty forty fifty sixty seventy eighty ninety'.split(),range(20,100,10)))
numbers.update(a=1, an=1, threescore=60, fourscore=80)

def count(text):
    total = group = 0
    for word in re.findall('[a-z]+',text.lower()):
        if word in ('and','was','were','in','all'):
            continue
        if word == 'thousand':
            total += group*1000
            group = 0
        elif word == 'hundred':
            group *= 100
        else:
            group += numbers[word]
    return total+group

def compare(path):
    verses = {}
    for line in Path(path).read_text(encoding='cp1252').splitlines():
        if line.startswith(('Ezr 2:', 'Ne 7:')):
            book,ref,text = line.split(' ',2)
            verses[book,int(ref.split(':')[1])] = text
    def value(book,i):
        return count(verses[book,i].strip('.,').rsplit(',',1)[-1])
    def total(book,i):
        return count(verses[book,i].split('together')[1])
    if total('Ezr',64)!=42360 or total('Ne',66)!=42360:
        raise ValueError('Check congregation totals')
    # Align by heading. Preserve the separate positions of Hashum and Bezai.
    matches = list(range(8,22))+[23,24,22,25,26,None]+list(range(27,34))+[None,34,35,37,36]+list(range(38,46))+[60,62]
    groups = 'Parosh|Shephatiah|Arah|Pahathmoab|Elam|Zattu|Zaccai|Bani / Binnui|Bebai|Azgad|Adonikam|Bigvai|Adin|Ater of Hezekiah|Bezai|Jorah / Hariph|Hashum|Gibbar / Gibeon|Bethlehem and Netophah|combined|Anathoth|Azmaveth / Bethazmaveth|Kirjatharim group / Kirjathjearim group|Ramah and Geba|Michmas|Bethel and Ai|Nebo / other Nebo|Magbish|Other Elam|Harim|Lod, Hadid and Ono|Jericho|Senaah|Jedaiah|Immer|Pashur|Priestly Harim|Levites|Asaph singers|Porters|Nethinims and Solomon’s servants|Unverified families'.split('|')
    rows = []
    for i,j,name in zip([*range(3,43),58,60],matches,groups,strict=True):
        if i == 22:
            continue
        left = value('Ezr',i)
        if i == 21:
            left += value('Ezr',22)
        right = value('Ne',j) if j else None
        rows.append((name,'21–22' if i==21 else str(i),left,j,right))
    if sorted(r[3] for r in rows if r[3]) != [*range(8,46),60,62]:
        raise ValueError('Incomplete Nehemiah register')
    print('# Return register comparison\n')
    print('Counts are from the pinned KJV text. Slashes mark proposed parallels only. Neither shared totals nor similar names establish individual identity. Ezra lists Bethlehem and Netophah separately. Nehemiah combines them. Magbish has no assigned counterpart.\n')
    print('| Group | Ezra 2 verse | Count | Nehemiah 7 verse | Count | Nehemiah minus Ezra |')
    print('|---|---:|---:|---:|---:|---:|')
    for name,i,left,j,right in rows:
        diff = '—' if right is None else '0' if left == right else f'{right-left:+d}'
        print(f'| {name} | {i} | {left:,} | {j or "—"} | {format(right,",") if right else "—"} | {diff} |')
    a = sum(r[2] for r in rows)
    b = sum(r[4] or 0 for r in rows)
    print(f'\nSelected subtotals are {a:,} in Ezra and {b:,} in Nehemiah. Both Ezra 2:64 and Nehemiah 7:66 give 42,360 for the congregation. Leave the differences unallocated. No missing people or family links are inferred.\n')
    print('The separately recorded singing men and women in Ezra 2:65 and Nehemiah 7:67 number 200 and 245. Keep them separate from the Asaph lines. Both passages list 7,337 servants. Leadership lists, priestly claims without a verified genealogy, animal counts and gifts are outside the group subtotals.')
if __name__ == '__main__':
    compare(sys.argv[1])
