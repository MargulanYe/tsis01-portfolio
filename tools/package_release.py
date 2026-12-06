"""Package the actual local release; never invent public hosting metadata."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib, json, os, shutil, subprocess, tempfile, zipfile
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output'
OUT.mkdir(exist_ok=True)
RELEASE = ROOT / 'release'
RELEASE.mkdir(exist_ok=True)
data = json.loads((ROOT/'docs/release.json').read_text())
def read_record(relative, default):
    path = ROOT/relative
    return json.loads(path.read_text(encoding='utf-8')) if path.exists() else default

hosted = read_record('docs/testing/hosted-results.json', {})
def hosted_ready(test_id):
    """A URL or top-level PASS alone is not sufficient deployment evidence."""
    public_url = str(hosted.get('public_url') or '')
    parsed = urlparse(public_url)
    if not (parsed.scheme == 'https' and parsed.hostname and not parsed.username and not parsed.password
            and hosted.get('checked_at') and str(hosted.get('status','')).upper() in ('PASS','PARTIAL')):
        return False
    selected = []
    for check in hosted.get('checks', []):
        if not isinstance(check, dict): continue
        mapped = check.get('maps_to', check.get('test_ids', []))
        if isinstance(mapped, str): mapped = [mapped]
        if test_id in mapped: selected.append(check)
    return bool(selected) and all(str(c.get('status','')).upper() in ('PASS','PASSED')
                                  and str(c.get('observed') or '').strip() for c in selected)

hosting_verified = hosted_ready('T16')
experience_verified = hosted_ready('T17')
if hosting_verified and data.get('public_url') and str(data['public_url']).rstrip('/') != str(hosted['public_url']).rstrip('/'):
    raise RuntimeError('release.json public_url does not match the verified hosted-results.json URL')
static_record = read_record('docs/testing/static-final.json', {})
browser_record = read_record('docs/testing/browser-final.json', {})
static_count = sum(c.get('status') == 'PASS' for c in static_record.get('results', []))
browser_count = sum(c.get('status') == 'PASS' for c in browser_record.get('tests', []))
hosted_count = sum(isinstance(c,dict) and str(c.get('status','')).upper() in ('PASS','PASSED') for c in hosted.get('checks', []))
ai_count = len(list((ROOT/'docs/evidence').glob('exchange-*.json')))
commit = subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
bundle = RELEASE/'history.bundle'
subprocess.run(['git','bundle','create',str(bundle),'--all'],cwd=ROOT,check=True,capture_output=True,text=True)
verified_bundle = subprocess.run(['git','bundle','verify',str(bundle)],cwd=ROOT,check=True,capture_output=True,text=True)

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def source_files():
    for p in sorted(ROOT.rglob('*')):
        rel=p.relative_to(ROOT)
        if not p.is_file() or any(x in {'.git','output','release','node_modules','__pycache__'} for x in rel.parts): continue
        if p.name.startswith('.env') or p.suffix in {'.pyc','.log'}: continue
        yield p,rel

source_archive=OUT/'02_Source.zip'
with zipfile.ZipFile(source_archive,'w',zipfile.ZIP_DEFLATED) as z:
    for p,rel in source_files(): z.write(p,str(Path('02_Source')/rel))
    z.write(bundle,'02_Source/history.bundle')

upload=OUT/'InfinityFree_Upload.zip'
with zipfile.ZipFile(upload,'w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted((ROOT/'site').rglob('*')):
        if p.is_file(): z.write(p,str(p.relative_to(ROOT/'site')))

with tempfile.TemporaryDirectory(prefix='tsis-package-check-') as td:
    temp=Path(td)
    with zipfile.ZipFile(source_archive) as z:
        assert all(not Path(n).is_absolute() and '..' not in Path(n).parts for n in z.namelist())
        z.extractall(temp)
    restored=temp/'02_Source'
    site_hashes={str(p.relative_to(ROOT/'site')):sha(p) for p in (ROOT/'site').rglob('*') if p.is_file()}
    extracted_hashes={str(p.relative_to(restored/'site')):sha(p) for p in (restored/'site').rglob('*') if p.is_file()}
    if site_hashes!=extracted_hashes: raise RuntimeError('Source extraction changed public files')
    for name in ['app.js','content.js']:
        subprocess.run(['node','--check',str(restored/'site/assets'/name)],check=True,capture_output=True,text=True)
    restored_git=temp/'git-restored'
    clone=subprocess.run(['git','clone',str(restored/'history.bundle'),str(restored_git)],check=True,capture_output=True,text=True)
    restored_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=restored_git,text=True).strip()
    if restored_commit!=commit: raise RuntimeError('Git bundle head mismatch')
    tracked_hashes={str(p.relative_to(restored_git/'site')):sha(p) for p in (restored_git/'site').rglob('*') if p.is_file()}
    if tracked_hashes!=site_hashes: raise RuntimeError('Working website differs from final source commit')

record={'status':'PASS','observed_at':datetime.now(timezone.utc).isoformat(),'source_commit':commit,
        'checks':['Source ZIP paths safe and extracted successfully','Extracted public files equal working files by SHA-256','Both extracted JavaScript files pass node --check','Git bundle verified and cloned successfully','Restored Git HEAD equals final source commit','Every restored committed public file equals the packaged public file'],
        'public_file_sha256':site_hashes,'bundle_note':verified_bundle.stdout.strip()+' '+verified_bundle.stderr.strip(),
        'scope':'Archive/code reproducibility check, not a hosted deployment or a fresh browser run from the extracted directory.'}
(ROOT/'docs/testing/package-verification.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')

url=str(hosted['public_url']) if hosting_verified else 'PENDING - public InfinityFree HTTPS deployment has not been verified'
launch=data.get('launch_date') or 'NOT RECORDED - report generation is not the launch date'
hosted_summary=('Public HTTPS/assets and hosted experience checks are recorded.' if hosting_verified and experience_verified
                else 'Public HTTPS/assets are verified; remaining hosted experience checks are pending.' if hosting_verified
                else 'Public HTTPS/assets have not been verified from mapped observed checks.')
limitations=[]
if not hosting_verified:
    limitations.append('InfinityFree public HTTPS/assets verification is pending; account creation alone is not a verified launch.')
elif not experience_verified:
    limitations.append('Some hosted language/navigation/mobile/form checks remain unverified.')
limitations.extend([
    'A second browser engine and physical-device test were not executed.',
    'Independent-person usability testing: '+str(data.get('human_test') or 'NOT RUN; no session recorded')+'.',
    'Owner review of translations/reflection: '+str(data.get('owner_translation_review') or 'PENDING')+'.',
    'Teacher supervision checkpoints: '+str(data.get('teacher_checkpoints') or 'No approvals recorded')+'.',
    'The draft form does not send email; a visitor sends through their own email app.',
    'No authentication, server database or analytics is included.',
])
limitations.extend(str(value) for value in hosted.get('limitations', []))
remaining_note=('The public URL above is supported by recorded hosted checks. Remaining reviews are listed in this record.' if hosting_verified
                else 'Do not submit PENDING as a public website URL. Complete verified launch and update this record.')
demo=f'''Software Engineering - TSIS #01
Student: Yezhekhan Margulan
Public HTTPS URL: {url}
Final source commit: {commit}
Release tag: {data.get('release_tag') or 'NOT RECORDED'}
Initial prototype commit: {data.get('initial_commit')}
Launch date: {launch}
Hosted verification time: {hosted.get('checked_at') or 'NOT RECORDED'}
Hosted status: {hosted_summary}
Vibe-coding platform: ChatGPT, GPT-6 Astra Pro; current-session multi-agent workflow
Authentication / test credentials: Not applicable. The website has no login.

Local validation: {static_count} bounded static checks and {browser_count} final Chromium browser checks passed.
The browser checks include 360/768/1440 CSS-pixel iframe layouts, three languages,
form validation, safe draft/copy behavior, focus, theme, error and storage fallbacks.
Recorded hosted checks with PASS status: {hosted_count}; these are separate from local checks.

Known limitations:
{chr(10).join('- '+item for item in limitations)}

{remaining_note}
No personal, email, hosting or repository passwords are included.
'''
(OUT/'04_Demo.txt').write_text(demo,encoding='utf-8')

publication_ru=(f'Сайт опубликован: {url}\nПубличный HTTPS и загрузка файлов подтверждены проверками.' if hosting_verified
                else 'Сайт и локальные доказательства подготовлены. Публичная HTTPS-публикация пока не подтверждена.')
if hosting_verified and not experience_verified:
    publication_ru+='\nЧасть проверок интерфейса на реальном хостинге ещё не завершена.'
next_url_action=('Публичный URL уже внесён в 04_Demo.txt; сверьте текущие ограничения и отчёт.' if hosting_verified
                 else 'Замените PENDING в 04_Demo.txt подтверждённым URL и обновите отчёт после запуска.')
email_url=str(hosted['public_url']) if hosting_verified else '[insert the verified InfinityFree HTTPS URL after deployment]'
guide=f'''КОМПЛЕКТ TSIS #01 — ЕЖЕХАН МАРГУЛАН

{publication_ru}

Что находится в основном архиве:
01_Report.pdf — инженерный отчёт, требования, дизайн, тесты, исправления, reflection.
02_Source/ — сайт, исходники, диаграммы, AI-записи, инструменты и Git history.bundle.
03_AI_Evidence.pdf — точные запросы и полные ответы {ai_count} реальных AI-обменов.
04_Demo.txt — сведения о релизе, проверенный URL при наличии и актуальные ограничения.

Как посмотреть сайт:
1. Распакуйте 02_Source.zip или основной архив.
2. Откройте 02_Source/site/index.html в браузере. Для точной проверки предпочтителен
   локальный HTTP: из 02_Source выполните node tools/serve.mjs и откройте указанный адрес.
3. Кнопки ҚАЗ / РУС / ENG переключают язык. Есть светлая и тёмная тема.

Порядок публикации или повторной загрузки:
1. Войдите в свой аккаунт на https://dash.infinityfree.com/; если аккаунта ещё нет,
   создайте его и подтвердите email.
2. Выберите созданный бесплатный хостинг и поддомен либо создайте новые бесплатно.
3. Распакуйте InfinityFree_Upload.zip. Загрузите СОДЕРЖИМОЕ архива прямо в htdocs
   нужного домена: htdocs/index.html, htdocs/assets/..., htdocs/404.html.
   Не загружайте исходный Git, отчёты, AI-переписку и пароли на публичный сайт.
4. Откройте реальный HTTPS-адрес и проверьте три языка, меню, форму и мобильный вид.
5. При новой загрузке повторите проверки и обновите launch evidence и документы.

Перед сдачей:
- Прочитайте переводы и reflection.
- Попросите другого человека протестировать сайт, запишите реальный отзыв по листу
  02_Source/docs/testing/human-test-sheet.md.
- Внесите фактические отзывы преподавателя, если они были.
- {next_url_action}

Получатель из задания: kibo.kz.contact.01@gmail.com
Тема: Software Engineering - TSIS #01 - Yezhekhan Margulan
Не добавляйте второй адрес преподавателя в копию.
Срок из PDF: 6 декабря 2026, 23:59:59; часовой пояс в задании не указан.
Письмо автоматически не отправлялось.
'''
(OUT/'START_HERE_RU.txt').write_text(guide,encoding='utf-8')
(OUT/'Submission_Email_Draft.txt').write_text(f'''DRAFT ONLY — review the actual URL and remaining assignment gates before sending.
To: kibo.kz.contact.01@gmail.com
Subject: Software Engineering - TSIS #01 - Yezhekhan Margulan

Dear Teaching Assistants,

Please find attached my Software Engineering TSIS #01 submission:
01_Report.pdf, 02_Source, 03_AI_Evidence.pdf and 04_Demo.txt.

Public website: {email_url}
Student: Yezhekhan Margulan
Programme: Information Systems, year 3, KBTU

Best regards,
Yezhekhan Margulan
''',encoding='utf-8')

required=[OUT/'01_Report.pdf',OUT/'03_AI_Evidence.pdf',OUT/'04_Demo.txt']
if all(p.exists() for p in required):
    full=OUT/'TSIS01_Yezhekhan_Margulan.zip'
    with zipfile.ZipFile(full,'w',zipfile.ZIP_DEFLATED) as z:
        for p in required:z.write(p,p.name)
        for p,rel in source_files():z.write(p,str(Path('02_Source')/rel))
        z.write(bundle,'02_Source/history.bundle')
    hashes=[]
    for p in sorted(OUT.iterdir()):
        if p.is_file() and p.name!='SHA256SUMS.txt':hashes.append(sha(p)+'  '+p.name)
    (OUT/'SHA256SUMS.txt').write_text('\n'.join(hashes)+'\n')
print(json.dumps({'source_commit':commit,'package_verification':'PASS','files':[{ 'name':p.name,'bytes':p.stat().st_size} for p in sorted(OUT.iterdir()) if p.is_file()]},ensure_ascii=False))
