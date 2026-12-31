"""Resolve existing verified Commons records to credited remote thumbnails.
No independent search. No credentials. No reference binaries on disk.
"""
# SPDX-License-Identifier: CC0-1.0
import hashlib
import json
import os
import re
import time
import sys
import urllib.parse as url
import urllib.request as web
from pathlib import Path

api = 'https://commons.wikimedia.org/w/api.php'
headers = {'User-Agent':'OpenPTY-References/1.0 (https://github.com/Rolilink/open-pty)'}
catalogue=Path('credits/pictures.json')


def read(p):
    return json.loads(Path(p).read_text())


def check():
    if any(p.exists() or p.is_symlink() for p in (Path('.cache/PAUSE'), Path(os.getenv('OPEN_PTY_PAUSE','.cache/PAUSE')))):
        sys.exit('Paused')


class NoRedirect(web.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise OSError('Redirect refused')


def download(uri, maximum, image=False):
    check()
    target=url.urlsplit(uri)
    assert target.scheme=='https' and target.netloc==('upload.wikimedia.org' if image else 'commons.wikimedia.org')
    if image:
        assert target.path.startswith('/wikipedia/commons/')
    req=web.Request(uri,headers=headers)
    with web.build_opener(NoRedirect).open(req,timeout=25) as r:
        kind=r.headers.get_content_type()
        if kind not in (('image/jpeg','image/png','image/webp') if image else ('application/json',)):
            raise ValueError(kind)
        data=r.read(maximum+1)
        if not 0<len(data)<=maximum:
            raise ValueError('File exceeds size limit')
        return data


def title(r):
    ref=url.urlsplit(r['url'])
    name=url.parse_qs(ref.query).get('title',[url.unquote(ref.path.split('/wiki/')[-1])])[0]
    return (name[0:5]+name[5:6].upper()+name[6:]).replace('_',' ').strip()


def eligible():
    for file in sorted(Path("evidence/blocks").glob("*.json")):
        yield from (p for p in read(file)["photos"] if not p.get("captureId"))
    for block in read('models/street_blocks.json').values():
        yield from read(block['evidence'])['photos']
    held=read('models/held.json')
    for site in read('models/native.json'):
        if site['native'] in held or site['generator'] in held:
            continue
        for s in read(site['native'].replace('.blend','.sources.json')):
            if (s['verified'] is True and url.urlsplit(s['url']).netloc=='commons.wikimedia.org'
                and title(s).startswith('File:') and (s.get('sha1') or s.get('sha256'))):
                yield s


def fetch(batch):
    params={'action':'query','format':'json','formatversion':2,'titles':'|'.join(sorted(batch)),
            'prop':'imageinfo','iiprop':'url|size|sha1|timestamp|extmetadata',
            'iiextmetadatafilter':'LicenseShortName|LicenseUrl|Restrictions','iiurlwidth':500}
    data=json.loads(download(api+'?'+url.urlencode(params),2000000))
    for p in data['query']['pages']:
        if p.get('imageinfo'):
            yield p['title'],p['imageinfo'][0]


def multiple_grants(s):
    # Some creators explicitly offer all CC BY-SA editions. The Commons
    # summary displays the newest version. Require the actual grant before
    # using the 3.0 option recorded for these older works.
    params={'action':'query','format':'json','formatversion':2,'titles':title(s),
            'prop':'revisions','rvprop':'content','rvslots':'main'}
    result=json.loads(download(api+'?'+url.urlencode(params),400000))
    rev=result['query']['pages'][0]['revisions'][0]['slots']['main']['content'].lower()
    return '{{self|gfdl|cc-by-sa-all}}' in rev and '{{delete' not in rev and 'copyvio' not in rev


def resolve(s,info):
    digest=info['sha1']
    # A name is not a version. Keep the registered source link on mismatch.
    if s.get('sha1'):
        if s['sha1']!=digest:
            return
    elif info['size']<28000000:
        original=download(info['url'].split('?')[0],info['size'],True)
        if hashlib.sha256(original).hexdigest()!=s['sha256'] or hashlib.sha1(original).hexdigest()!=digest:
            return
    else:
        return
    if info['width']<=500 and info['width']>250:
        params={'action':'query','format':'json','formatversion':2,'titles':title(s),
                'prop':'imageinfo','iiprop':'url|sha1','iiurlwidth':250}
        data=json.loads(download(api+'?'+url.urlencode(params),400000))
        thumb=data['query']['pages'][0]['imageinfo'][0]
        if thumb['sha1']!=digest:
            return
        info.update(thumb)
    thumbs=info.get('thumburl','').split('?')[0]
    parsed=url.urlsplit(thumbs)
    if (parsed.netloc not in ('upload.wikimedia.org','thumb.wikimedia.org') or not parsed.path.startswith('/wikipedia/commons/thumb/')
        or parsed.scheme!='https' or parsed.query or parsed.fragment or not 1<info.get('thumbwidth',0)<=640):
        return
    remote=info.get('extmetadata',{}).get('LicenseShortName',{}).get('value','').replace(' ','-')
    if remote=='CC0':
        remote='CC0-1.0'
    if remote!=s['license']:
        if not (remote=='CC-BY-SA-4.0' and s['license']=='CC-BY-SA-3.0' and multiple_grants(s)):
            return
    return dict(sha1=digest,thumbnail=thumbs,width=info['thumbwidth'],height=info['thumbheight'])


def main():
    check()
    old=read(catalogue) if catalogue.exists() else {}
    rows=list(eligible())
    result={}
    jobs={}
    for row in rows:
        key=row.get('sha1') or row['sha256']
        if key in old and '--refresh' not in sys.argv:
            result[key]=old[key]
        else:
            jobs[title(row)]=row
    names=list(jobs)
    for i in range(0,len(names),12):
        batch=names[i:i+12]
        try:
            for name,image in fetch(batch):
                if name not in jobs:
                    continue
                row=jobs[name]
                key=row.get('sha1') or row['sha256']
                try:
                    entry=resolve(row,image)
                    if entry:
                        result[key]=entry
                    else:
                        print('Link only',name[:65])
                except (OSError,ValueError,AssertionError) as err:
                    print('Skipped',name[:42],str(err)[:70])
                if not row.get('sha1'):
                    time.sleep(1.1)
        except (KeyError,OSError,ValueError) as err:
            print('Unavailable batch',i,str(err)[:70])
        print(i,len(result),flush=True)
        time.sleep(1.2)
    check()
    if catalogue.is_symlink() or (set(old)-set(result) and '--refresh' in sys.argv):
        sys.exit('Review missing or changed pictures before replacement')
    catalogue.write_text(json.dumps(result,indent=2,ensure_ascii=False,sort_keys=True)+'\n')
    print('Verified thumbnails',len(result),'from',len(set(s.get('sha1') or s['sha256'] for s in rows)),'unique photo digests')


if __name__=='__main__':
    main()
