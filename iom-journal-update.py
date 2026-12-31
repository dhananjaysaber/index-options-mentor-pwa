#!/usr/bin/env python3
"""Index Options Mentor: journal server update (lets the app page through ALL saved trades).

Changes only two files of the journal service (store.py, service.py) and restarts only the journal service.
It never touches the order host, real money, nginx, the journal data, the daily timer or any other service.
It refuses to run if the installed files are not versions it knows, tests the new code on a COPY of the journal first,
and puts the old files back if anything fails.
"""
import base64, hashlib, json, os, py_compile, shutil, sqlite3, subprocess, sys, tempfile, time, zlib
from pathlib import Path

PAYLOAD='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'
KNOWN={"service.py": ["216aac729a31646f0382325f77161c37d9ed6e2785e34d5805a533cf6de986c0"], "store.py": ["f1a5b2fdefdd5d99a38e2d6dac19f851d5ae7bc91e5d4521a5216b99d6332e56"]}
TEST=os.environ.get('IOM_JOURNAL_UPDATE_TEST')=='1'
TARGET=Path(os.environ.get('IOM_JOURNAL_TARGET','/opt/index-options-mentor/journal'))
DATA=Path(os.environ.get('IOM_JOURNAL_DATA','/var/lib/index-options-mentor/journal'))
SERVICE='index-options-journal.service'
NAMES=('store.py','service.py')

def sha(data):return hashlib.sha256(data).hexdigest()
def say(text):print(text,flush=True)
def fail(text):
    say('STOP: '+text);sys.exit(1)
def run(*cmd,**kw):return subprocess.run(cmd,check=True,**kw)
def health():
    if TEST:
        code='import sys;sys.path.insert(0,sys.argv[1]);import store;print(store.Journal(sys.argv[2]).health()["trades"])'
        out=subprocess.run([sys.executable,'-I','-c',code,str(TARGET),str(DATA/'journal.sqlite3')],capture_output=True,text=True,timeout=60)
    else:
        out=subprocess.run(['sudo','-u','mentor','/usr/bin/python3',str(TARGET/'service.py'),'health'],capture_output=True,text=True,timeout=60)
    if out.returncode:raise RuntimeError('health check failed: '+out.stderr.strip()[-200:])
    text=out.stdout.strip()
    if TEST:return int(text)
    data=json.loads(text)
    if not data.get('ok') or data.get('storage')!='sqlite':raise RuntimeError('journal did not report ok sqlite storage')
    return int(data['trades'])

def main():
    if not TEST and os.geteuid()!=0:fail('Run this with sudo.')
    package=json.loads(zlib.decompress(base64.b64decode(PAYLOAD)))
    new={n:base64.b64decode(package['files'][n]) for n in NAMES}
    for n in NAMES:
        if sha(new[n])!=package['sha256'][n]:fail('The package is damaged ('+n+'). Nothing was changed.')
    for n in NAMES:
        if not (TARGET/n).is_file():fail(n+' is not installed in '+str(TARGET)+'. Nothing was changed.')
    old={n:(TARGET/n).read_bytes() for n in NAMES}
    if all(sha(old[n])==sha(new[n]) for n in NAMES):
        say('Already up to date. Nothing was changed.');return
    for n in NAMES:
        if sha(old[n]) not in KNOWN[n] and sha(old[n])!=sha(new[n]):
            fail('The installed '+n+' is not a version I know, so I did not change anything.')
    db=DATA/'journal.sqlite3'
    if not db.is_file():fail('The journal database was not found. Nothing was changed.')
    if not TEST:
        if subprocess.run(['systemctl','is-active','--quiet',SERVICE]).returncode:fail('The journal service is not running. Nothing was changed.')
    before=health()
    say('Journal now holds '+str(before)+' trades.')

    # 1) Try the new code on a COPY of the real journal. The real one is only read.
    with tempfile.TemporaryDirectory(prefix='iom-journal-test-') as tmp:
        stage=Path(tmp)/'code';stage.mkdir()
        for n in NAMES:(stage/n).write_bytes(new[n]);py_compile.compile(str(stage/n),doraise=True,cfile=str(Path(tmp)/(n+'c')))
        copy=Path(tmp)/'copy.sqlite3'
        src=sqlite3.connect('file:'+str(db)+'?mode=ro',uri=True,timeout=30);dst=sqlite3.connect(copy)
        src.backup(dst);src.close();dst.close()
        probe='''
import sys,sqlite3
sys.path.insert(0,sys.argv[1]);import store
j=store.Journal(sys.argv[2])
closed=sqlite3.connect(sys.argv[2]).execute("SELECT COUNT(*) FROM trades WHERE closed=1").fetchone()[0]
first=j.list_trades(5,0)
assert first["ok"] and first["total"]==closed and first["offset"]==0 and len(first["trades"])==min(5,closed),"first page"
seen=[];offset=0
while True:
    page=j.list_trades(500,offset)
    assert page["total"]==closed,"total changed"
    if not page["trades"]:break
    seen+= [t.get("id") for t in page["trades"]];offset+=len(page["trades"])
assert len(seen)==closed and len(set(seen))==closed,"paging lost or repeated trades"
old=j.list_trades(1000)
assert len(old["trades"])==min(1000,closed),"old-style call"
print(closed)
'''
        out=subprocess.run([sys.executable,'-I','-c',probe,str(stage),str(copy)],capture_output=True,text=True,timeout=120)
        if out.returncode:fail('The new code failed its test on a copy of your journal, so nothing was changed. '+out.stderr.strip()[-300:])
        say('Test on a copy of your journal passed: all '+out.stdout.strip()+' closed trades paged with no gaps and no repeats.')

    # 2) Back up the two old files, install, restart only the journal service.
    backup=TARGET.parent/('journal-update-backup-'+time.strftime('%Y%m%d-%H%M%S'))
    backup.mkdir(mode=0o700)
    for n in NAMES:shutil.copy2(TARGET/n,backup/n)
    def put(files):
        for n in NAMES:
            tmpfile=TARGET/(n+'.new');tmpfile.write_bytes(files[n]);os.chmod(tmpfile,0o640)
            if not TEST:shutil.chown(tmpfile,'root','mentor')
            os.replace(tmpfile,TARGET/n)
    def restart():
        if not TEST:run('systemctl','restart',SERVICE)
    def settled():
        if TEST:return
        for _ in range(40):
            time.sleep(.5)
            if subprocess.run(['systemctl','is-active','--quiet',SERVICE]).returncode==0:
                time.sleep(3)
                if subprocess.run(['systemctl','is-active','--quiet',SERVICE]).returncode==0:return
        raise RuntimeError('journal service did not stay running')
    try:
        put(new);restart();settled()
        after=health()
        if after!=before:raise RuntimeError('trade count changed ('+str(before)+' -> '+str(after)+')')
    except Exception as error:
        say('Problem: '+str(error)+' - putting the old files back.')
        put(old);restart()
        try:settled();say('Old files restored and the journal service is running. Your trades were not touched.')
        except Exception as again:say('Old files restored, but the service check failed: '+str(again)+'. Tell Claude right away.')
        sys.exit(1)
    say('{"ok": true, "stage": "JOURNAL_PAGING_INSTALLED", "trades": '+str(after)+', "orderHostTouched": false, "realMoneyTouched": false, "journalDataChanged": false}')
    say('Old files are saved in '+str(backup))

if __name__=='__main__':main()
